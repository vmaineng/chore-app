"""Create a family and its first parent.

Run from the backend folder:
    python -m scripts.create_family "Vang Family" mai "Mai"
(arguments: family name, login username, display name; it asks for the password)
"""
import getpass
import sys

from fastapi import HTTPException

from app import cognito
from app.db import SessionLocal
from app.models import Family, User


def main(family_name: str, username: str, display_name: str) -> None:
    password = getpass.getpass("Password (8+ characters): ")
    try:
        sub = cognito.create_user(username, password)
    except HTTPException as e:
        sys.exit(f"Could not create user: {e.detail}")

    with SessionLocal() as db:
        family = Family(name=family_name)
        db.add(family)
        db.flush()  # assigns family.id
        db.add(
            User(family_id=family.id, cognito_sub=sub, name=display_name, role="admin")
        )
        db.commit()
    print(f"Created {family_name} with parent login '{username}'.")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])