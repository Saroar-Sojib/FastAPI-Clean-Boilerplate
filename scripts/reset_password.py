"""Reset an existing user's password directly in the database.

    python -m scripts.reset_password user@example.com --password 'S3cret!pass'
    python -m scripts.reset_password user@example.com            # prompts for the password

The user must already exist. Passwords are stored as bcrypt hashes, so this
sets a brand-new password rather than recovering the old one. Every active
session for the user is left untouched here; have them sign in again with the
new password.
"""
import argparse
import asyncio
import getpass
import sys

import app.main  # noqa: F401  load every model so relationships resolve
from app.infrastructure.database import AsyncSessionLocal
from app.modules.users.repositories.user_repository import UserRepository
from app.modules.users.services.password_service import hash_password

MIN_PASSWORD_LEN = 8


async def main(email: str, password: str) -> None:
    if len(password) < MIN_PASSWORD_LEN:
        sys.exit(f"Password must be at least {MIN_PASSWORD_LEN} characters.")

    async with AsyncSessionLocal() as db:
        users = UserRepository(db)
        user = await users.get_by_email(email)
        if user is None:
            sys.exit(f"User {email} not found (or soft-deleted).")

        await users.update(user, {"hashed_password": await hash_password(password)})

    print(f"Password updated for {email}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("email")
    parser.add_argument(
        "--password",
        default=None,
        help="New password. Omit to be prompted securely (input is hidden).",
    )
    args = parser.parse_args()

    new_password = args.password
    if new_password is None:
        new_password = getpass.getpass("New password: ")
        if new_password != getpass.getpass("Confirm new password: "):
            sys.exit("Passwords do not match.")

    asyncio.run(main(args.email, new_password))
