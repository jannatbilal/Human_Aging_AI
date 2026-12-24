"""
Accounts, passwords and tokens.

How it works, in one paragraph: an administrator creates accounts with
create_user.py. A person posts their email and password to /auth/login and
gets back a signed token. The browser sends that token on every request that
changes something. This module checks the signature, looks the account up,
and either lets the request through or refuses it.

Three things this module deliberately does not do:

  * It does not store passwords. Only a bcrypt hash is kept, and bcrypt is
    built so that the hash cannot be turned back into the password.
  * It has no sign-up endpoint. A logged-in reviewer can approve research
    records, so letting anyone register would hand that power to anyone.
  * It does not fall back to "no security" when AUTH_SECRET is missing. The
    protected routes refuse every request instead, because a platform that
    quietly stops checking is worse than one that stops working.
"""

import os
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from backend.db import get_connection

try:
    import bcrypt
except ImportError:  # pragma: no cover
    bcrypt = None

try:
    import jwt
except ImportError:  # pragma: no cover
    jwt = None


# --------------------------------------------------------------------------
# Settings
# --------------------------------------------------------------------------

# The key the tokens are signed with. Kept in the environment, never in a
# file that goes into git. Change it and every existing token stops working,
# which is also how you log everybody out.
AUTH_SECRET = os.environ.get("AUTH_SECRET", "").strip()

# How long a login lasts. Long enough for a working session, short enough
# that a token copied off a shared machine is not useful for long.
TOKEN_HOURS = int(os.environ.get("AUTH_TOKEN_HOURS", "12"))

ALGORITHM = "HS256"

# Ranked, so a check can ask for "reviewer or better" in one comparison.
ROLE_RANK = {"viewer": 0, "reviewer": 1, "admin": 2}

bearer = HTTPBearer(auto_error=False)


def secret_is_set():
    return bool(AUTH_SECRET)


def _missing_secret_error():
    return HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail=(
            "AUTH_SECRET is not set, so logins cannot be verified and every "
            "protected route is closed. Set it in the environment and restart "
            "the backend. See README-AUTH.md."
        ),
    )


# --------------------------------------------------------------------------
# Passwords
# --------------------------------------------------------------------------

def hash_password(password):
    """Turn a password into a bcrypt hash for storing."""
    if bcrypt is None:
        raise RuntimeError('bcrypt is not installed. Run: pip install "bcrypt"')
    # bcrypt reads at most 72 bytes and silently ignores the rest, so a longer
    # password is rejected rather than quietly truncated.
    raw = password.encode("utf-8")
    if len(raw) > 72:
        raise ValueError("Password is too long: bcrypt accepts up to 72 bytes.")
    return bcrypt.hashpw(raw, bcrypt.gensalt()).decode("ascii")


def check_password(password, stored_hash):
    """True when the password matches the stored hash."""
    if bcrypt is None:
        return False
    try:
        return bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("ascii"))
    except (ValueError, TypeError):
        # A malformed hash in the database must read as "wrong password",
        # never as an error that could be told apart from a wrong password.
        return False


# A real bcrypt hash of a random string. Verified against when the email is
# unknown, so a wrong email and a wrong password take about the same time and
# the response cannot be used to find out which emails exist.
_DUMMY_HASH = (
    bcrypt.hashpw(secrets.token_bytes(16), bcrypt.gensalt()).decode("ascii")
    if bcrypt is not None else ""
)


# --------------------------------------------------------------------------
# Tokens
# --------------------------------------------------------------------------

def create_token(user):
    """Sign a token for a user record."""
    if jwt is None:
        raise RuntimeError("PyJWT is not installed. Run: pip install PyJWT")
    if not AUTH_SECRET:
        raise _missing_secret_error()

    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user["user_id"]),
        "email": user["email"],
        "role": user["role"],
        "iat": now,
        "exp": now + timedelta(hours=TOKEN_HOURS),
    }
    return jwt.encode(payload, AUTH_SECRET, algorithm=ALGORITHM)


def _decode(token):
    try:
        return jwt.decode(token, AUTH_SECRET, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Your session has expired. Please sign in again.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid sign-in token.",
            headers={"WWW-Authenticate": "Bearer"},
        )


# --------------------------------------------------------------------------
# Looking accounts up
# --------------------------------------------------------------------------

def find_user_by_email(email):
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT user_id, email, password_hash, full_name, role, is_active "
            "FROM users WHERE LOWER(email) = LOWER(%s)",
            (email,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def find_user_by_id(user_id):
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT user_id, email, full_name, role, is_active, last_login_at "
            "FROM users WHERE user_id = %s",
            (user_id,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def record_login(user_id):
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE users SET last_login_at = to_char(NOW(), 'YYYY-MM-DD HH24:MI:SS') "
            "WHERE user_id = %s",
            (user_id,),
        )
        conn.commit()
    finally:
        conn.close()


def authenticate(email, password):
    """Return the user when the email and password match, otherwise None."""
    user = find_user_by_email(email)

    if user is None:
        # Still run a hash check, so an unknown email does not answer faster
        # than a known one with a wrong password.
        check_password(password, _DUMMY_HASH)
        return None

    if not check_password(password, user["password_hash"]):
        return None

    if not user["is_active"]:
        return None

    return user


# --------------------------------------------------------------------------
# The checks routes use
# --------------------------------------------------------------------------

def current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer)):
    """The signed-in user, or None when no usable token was sent.

    Used by routes that behave differently for a signed-in person but do not
    require one.
    """
    if credentials is None or not credentials.credentials:
        return None
    if not AUTH_SECRET:
        raise _missing_secret_error()

    payload = _decode(credentials.credentials)
    user = find_user_by_id(payload.get("sub"))

    # The account may have been disabled or deleted since the token was
    # issued, so the database decides, not the token.
    if user is None or not user["is_active"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="This account is no longer active.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def require_role(minimum):
    """Build a dependency that demands at least this role.

        @app.post("/thing", dependencies=[Depends(require_role("reviewer"))])

    A request with no token gets 401 (sign in). A request from a signed-in
    person whose role is too low gets 403 (signed in, but not allowed), so
    the two situations are not confused in the interface.
    """
    needed = ROLE_RANK[minimum]

    def check(user=Depends(current_user)):
        if not AUTH_SECRET:
            raise _missing_secret_error()
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Please sign in to do this.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        if ROLE_RANK.get(user["role"], 0) < needed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    "This needs the %s role. Your account is %s."
                    % (minimum, user["role"])
                ),
            )
        return user

    return check


# Shorthands for the two levels the routes actually use.
require_reviewer = require_role("reviewer")
require_admin = require_role("admin")
