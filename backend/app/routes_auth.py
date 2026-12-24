from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app import cognito, schemas
from app.auth import require
from app.db import get_db
from app.models import User
from app.permissions import Permission

router = APIRouter()


class LoginBody(BaseModel):
    username: str = Field(min_length=1)
    password: str = Field(min_length=1)


class TokenOut(BaseModel):
    access_token: str
    expires_in: int


class KidCreate(BaseModel):
    name: str = Field(min_length=1)
    username: str = Field(min_length=3)
    password: str = Field(min_length=8)


@router.post("/auth/login", response_model=TokenOut)
def login(body: LoginBody):
    return cognito.login(body.username, body.password)


@router.post("/kids", response_model=schemas.UserOut, status_code=201)
def create_kid(
    body: KidCreate,
    user: User = Depends(require(Permission.USERS_MANAGE)),
    db: Session = Depends(get_db),
):
    sub = cognito.create_user(body.username, body.password)
    kid = User(family_id=user.family_id, cognito_sub=sub, name=body.name, role="kid")
    db.add(kid)
    db.commit()
    db.refresh(kid)
    return kid