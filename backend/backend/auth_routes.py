"""
The sign-in endpoints.

There is no sign-up route here, on purpose. Accounts are created by an
administrator with create_user.py.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from backend.auth import (
    TOKEN_HOURS,
    authenticate,
    check_password,
    create_token,
    current_user,
    find_user_by_email,
    hash_password,
    record_login,
    require_admin,
    secret_is_set,
)
from backend.db import get_connection

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=200)


class PasswordChange(BaseModel):
    current_password: str = Field(min_length=1, max_length=200)
    new_password: str = Field(min_length=10, max_length=72)


def _public(user):
    """The fields the browser is allowed to see. Never the hash."""
    return {
        "user_id": user["user_id"],
        "email": user["email"],
        "full_name": user.get("full_name"),
        "role": user["role"],
    }


@router.get("/status")
def auth_status():
    """Whether sign-in is working at all.

    The front end asks this before showing a sign-in form, so that a missing
    AUTH_SECRET produces a clear message instead of a login box that can
    never succeed.
    """
    conn = get_connection()
    try:
        row = conn.execute("SELECT COUNT(*) AS n FROM users WHERE is_active").fetchone()
        accounts = row["n"]
    except Exception:
        accounts = None
    finally:
        conn.close()

    return {
        "sign_in_available": secret_is_set(),
        "active_accounts": accounts,
        "session_hours": TOKEN_HOURS,
        "note": (
            None if secret_is_set()
            else "AUTH_SECRET is not set on the backend, so signing in is closed."
        ),
    }


@router.post("/login")
def login(body: LoginRequest):
    if not secret_is_set():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AUTH_SECRET is not set on the backend, so signing in is closed.",
        )

    user = authenticate(body.email, body.password)

    if user is None:
        # One message for every failure: wrong email, wrong password, or a
        # disabled account. Telling them apart would let someone find out
        # which addresses have accounts.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email or password is incorrect.",
        )

    record_login(user["user_id"])

    return {
        "access_token": create_token(user),
        "token_type": "bearer",
        "expires_in_hours": TOKEN_HOURS,
        "user": _public(user),
    }


@router.get("/me")
def me(user=Depends(current_user)):
    """Who the current token belongs to, or null when there is no token."""
    return {"user": _public(user) if user else None}


@router.post("/logout")
def logout():
    """Ends the session on the browser's side.

    The token is signed and self-contained, so there is nothing to delete on
    the server: the browser discards it. Kept as a route so the front end has
    one obvious thing to call, and so the behaviour is written down rather
    than assumed.
    """
    return {
        "status": "success",
        "message": "Signed out. The browser has discarded the token.",
    }


@router.post("/change-password")
def change_password(body: PasswordChange, user=Depends(current_user)):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Please sign in first.",
        )

    full = find_user_by_email(user["email"])
    if full is None or not check_password(body.current_password, full["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Your current password is incorrect.",
        )

    conn = get_connection()
    try:
        conn.execute(
            "UPDATE users SET password_hash = %s WHERE user_id = %s",
            (hash_password(body.new_password), user["user_id"]),
        )
        conn.commit()
    finally:
        conn.close()

    return {
        "status": "success",
        "message": "Password changed. Other sessions stay signed in until they expire.",
    }


@router.get("/users", dependencies=[Depends(require_admin)])
def list_users():
    """Admin only: who has an account. No hashes."""
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT user_id, email, full_name, role, is_active, created_at, last_login_at "
            "FROM users ORDER BY user_id"
        ).fetchall()
        return {"total": len(rows), "users": [dict(r) for r in rows]}
    finally:
        conn.close()
