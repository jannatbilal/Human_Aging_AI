"""
Creates an account. There is no sign-up page, so this is the only way one
gets made.

    cd Human_Aging_AI\\backend
    python create_user.py

It asks for the email, name, role and password. The password is typed
without being shown and is never passed as a command-line argument, so it
does not end up in the shell history or in the list of running processes.

To change an existing account's password or role, run it again with the same
email: it offers to update instead of failing.
"""

import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from backend.auth import ROLE_RANK, hash_password  # noqa: E402
from backend.db import DATABASE_URL, get_connection  # noqa: E402

MIN_LENGTH = 10


def ask(prompt, default=None):
    suffix = " [%s]: " % default if default else ": "
    value = input(prompt + suffix).strip()
    return value or (default or "")


def ask_password():
    while True:
        first = getpass.getpass("Password (not shown as you type): ")

        if len(first) < MIN_LENGTH:
            print("  Too short — use at least %d characters.\n" % MIN_LENGTH)
            continue
        if len(first.encode("utf-8")) > 72:
            print("  Too long — bcrypt accepts up to 72 bytes.\n")
            continue

        second = getpass.getpass("Type it again: ")
        if first != second:
            print("  The two did not match. Try again.\n")
            continue

        return first


def main():
    if not DATABASE_URL:
        sys.exit(
            "DATABASE_URL is not set, so there is no database to add the account to.\n"
            "See README-POSTGRES.md, step 2."
        )

    print("Create an account for the Human Aging AI platform")
    print("-" * 52)

    email = ask("Email")
    if "@" not in email or len(email) < 5:
        sys.exit("That does not look like an email address.")

    conn = get_connection()
    try:
        existing = conn.execute(
            "SELECT user_id, email, role FROM users WHERE LOWER(email) = LOWER(%s)",
            (email,),
        ).fetchone()

        if existing:
            print("\nAn account with that email already exists (role: %s)."
                  % existing["role"])
            if ask("Update its password and role? (yes/no)", "no").lower() not in ("y", "yes"):
                print("Nothing changed.")
                return

        full_name = ask("Full name", email.split("@")[0])

        print("\nRoles:")
        print("  viewer    read only, the same as not signing in")
        print("  reviewer  submit evidence, approve and reject records")
        print("  admin     everything, plus imports, backups and accounts")
        role = ask("Role", "reviewer").lower()
        if role not in ROLE_RANK:
            sys.exit("Unknown role: %s" % role)

        print()
        password = ask_password()

        if existing:
            conn.execute(
                "UPDATE users SET password_hash = %s, full_name = %s, role = %s, "
                "is_active = TRUE WHERE user_id = %s",
                (hash_password(password), full_name, role, existing["user_id"]),
            )
            conn.commit()
            print("\nUpdated %s (role: %s)." % (email, role))
        else:
            row = conn.execute(
                "INSERT INTO users (email, password_hash, full_name, role) "
                "VALUES (%s, %s, %s, %s) RETURNING user_id",
                (email, hash_password(password), full_name, role),
            ).fetchone()
            conn.commit()
            print("\nCreated %s (role: %s, id %d)." % (email, role, row["user_id"]))

        print("\nThey can now sign in on the website.")
        print("Reminder: the backend needs AUTH_SECRET set, or sign-in stays closed.")

    finally:
        conn.close()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCancelled.")
