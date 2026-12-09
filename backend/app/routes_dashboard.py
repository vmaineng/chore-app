import uuid
from datetime import date

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import schemas
from app.auth import require
from app.db import get_db
from app.models import ChoreDefinition, ChoreInstance, Family, PrizeRule, User
from app.permissions import Permission

router = APIRouter()


class DevUserOut(BaseModel):
    id: uuid.UUID
    name: str
    role: str
    family_name: str


class ApprovalOut(BaseModel):
    instance_id: uuid.UUID
    kid_name: str
    title: str
    points: int
    due_date: date


@router.get("/dev/users", response_model=list[DevUserOut])
def dev_users(db: Session = Depends(get_db)):
    """DEV ONLY: powers the login picker. Delete when Cognito arrives."""
    rows = db.execute(
        select(
            User.id,
            User.name,
            User.role,
            Family.name.label("family_name"),
        )
        .join(Family, Family.id == User.family_id)
        .order_by(Family.name, User.role, User.name)
    )
    return [dict(r._mapping) for r in rows]


@router.get("/kids", response_model=list[schemas.UserOut])
def list_kids(
    user: User = Depends(require(Permission.USERS_MANAGE)),
    db: Session = Depends(get_db),
):
    return db.scalars(
        select(User)
        .where(User.family_id == user.family_id, User.role == "kid")
        .order_by(User.name)
    ).all()


@router.get("/chores", response_model=list[schemas.ChoreOut])
def list_chores(
    user: User = Depends(require(Permission.CHORES_WRITE)),
    db: Session = Depends(get_db),
):
    return db.scalars(
        select(ChoreDefinition)
        .where(ChoreDefinition.family_id == user.family_id, ChoreDefinition.active)
        .order_by(ChoreDefinition.title)
    ).all()


@router.get("/approvals", response_model=list[ApprovalOut])
def list_approvals(
    user: User = Depends(require(Permission.COMPLETIONS_APPROVE)),
    db: Session = Depends(get_db),
):
    rows = db.execute(
        select(
            ChoreInstance.id.label("instance_id"),
            User.name.label("kid_name"),
            ChoreDefinition.title,
            ChoreDefinition.points,
            ChoreInstance.due_date,
        )
        .join(ChoreDefinition, ChoreDefinition.id == ChoreInstance.definition_id)
        .join(User, User.id == ChoreDefinition.assigned_to)
        .where(
            ChoreDefinition.family_id == user.family_id,
            ChoreInstance.status == "done",
        )
        .order_by(ChoreInstance.due_date, User.name)
    )
    return [dict(r._mapping) for r in rows]


@router.get("/prize-rules", response_model=list[schemas.PrizeRuleOut])
def list_prize_rules(
    user: User = Depends(require(Permission.CHORES_READ)),
    db: Session = Depends(get_db),
):
    return db.scalars(
        select(PrizeRule)
        .where(PrizeRule.family_id == user.family_id, PrizeRule.active)
        .order_by(PrizeRule.required_points)
    ).all()