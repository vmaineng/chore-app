from collections.abc import Callable

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.models import User
from app.permissions import ROLE_PERMISSIONS, Permission

ISSUER = (
    f"https://cognito-idp.{settings.cognito_region}.amazonaws.com/"
    f"{settings.cognito_user_pool_id}"
)
# Cognito publishes its public signing keys here; PyJWKClient caches them.
_jwks = jwt.PyJWKClient(f"{ISSUER}/.well-known/jwks.json")
_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> User:
    if creds is None:
        raise HTTPException(401, "missing bearer token")
    token = creds.credentials
    try:
        key = _jwks.get_signing_key_from_jwt(token).key
        claims = jwt.decode(
            token,
            key,
            algorithms=["RS256"],
            issuer=ISSUER,
            options={"verify_aud": False},  # access tokens use client_id, not aud
        )
    except jwt.PyJWTError:
        raise HTTPException(401, "invalid or expired token")

    if (
        claims.get("token_use") != "access"
        or claims.get("client_id") != settings.cognito_client_id
    ):
        raise HTTPException(401, "wrong kind of token")

    user = db.scalar(select(User).where(User.cognito_sub == claims["sub"]))
    if user is None:
        raise HTTPException(401, "unknown user")
    return user


def require(permission: Permission) -> Callable[..., User]:
    def checker(user: User = Depends(get_current_user)) -> User:
        if permission not in ROLE_PERMISSIONS[user.role]:
            raise HTTPException(403, f"missing permission: {permission}")
        return user

    return checker