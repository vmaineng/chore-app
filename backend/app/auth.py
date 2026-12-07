import uuid
from collections.abc import Callable

from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User
from app.permissions import ROLE_PERMISSIONS, Permission


def get_current_user(
    x_user_id: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    """DEV ONLY: trusts an X-User-Id header. Replace this one function with
    JWT (Cognito) verification later; nothing else needs to change."""
    if not x_user_id:
        raise HTTPException(401, "missing X-User-Id header")
    try:
        user_id = uuid.UUID(x_user_id)
    except ValueError:
        raise HTTPException(401, "invalid user id")
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(401, "unknown user")
    return user


def require(permission: Permission) -> Callable[..., User]:
    def checker(user: User = Depends(get_current_user)) -> User:
        if permission not in ROLE_PERMISSIONS[user.role]:
            raise HTTPException(403, f"missing permission: {permission}")
        return user

    return checker