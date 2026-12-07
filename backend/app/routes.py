import uuid
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import schemas, services
from app.auth import get_current_user, require
from app.db import get_db
from app.models import ChoreDefinition, ChoreInstance, Family, PrizeRule, User
from app.permissions import Permission

router = APIRouter()


def kid_visible_to(db: Session, kid_id: uuid.UUID, viewer: User) -> User:
    """A kid can see only themselves; an admin can see kids in their own family.
    Other families get a 404 so we don't reveal that the kid exists."""
    kid = db.get(User, kid_id)
    if kid is None or kid.role != "kid" or kid.family_id != viewer.family_id:
        raise HTTPException(404, "kid not found")
    if viewer.role == "kid" and viewer.id != kid.id:
        raise HTTPException(403, "you can only view your own chores")
    return kid


def load_instance(
    db: Session, instance_id: uuid.UUID, user: User
) -> tuple[ChoreInstance, ChoreDefinition]:
    row = db.execute(
        select(ChoreInstance, ChoreDefinition)
        .join(ChoreDefinition, ChoreDefinition.id == ChoreInstance.definition_id)
        .where(ChoreInstance.id == instance_id)
    ).first()
    if row is None or row[1].family_id != user.family_id:
        raise HTTPException(404, "chore not found")
    return row[0], row[1]


# --- Bootstrap endpoints (open for now; Cognito signup replaces these) ---------


@router.post("/families", response_model=schemas.FamilyOut, status_code=201)
def create_family(body: schemas.FamilyCreate, db: Session = Depends(get_db)):
    family = Family(name=body.name, timezone=body.timezone)
    db.add(family)
    db.commit()
    db.refresh(family)
    return family


@router.post("/users", response_model=schemas.UserOut, status_code=201)
def create_user(body: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.get(Family, body.family_id) is None:
        raise HTTPException(404, "family not found")
    user = User(
        family_id=body.family_id,
        name=body.name,
        role=body.role,
        # Placeholder until Cognito exists; the real value will be the JWT "sub".
        cognito_sub=f"dev-{uuid.uuid4()}",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


# --- Everything below needs a logged-in user ----------------------------------


@router.get("/me", response_model=schemas.UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.post("/chores", response_model=schemas.ChoreOut, status_code=201)
def create_chore(
    body: schemas.ChoreCreate,
    user: User = Depends(require(Permission.CHORES_WRITE)),
    db: Session = Depends(get_db),
):
    kid = db.get(User, body.assigned_to)
    if kid is None or kid.family_id != user.family_id or kid.role != "kid":
        raise HTTPException(400, "assigned_to must be a kid in your family")
    chore = ChoreDefinition(family_id=user.family_id, **body.model_dump())
    db.add(chore)
    db.commit()
    db.refresh(chore)
    return chore


@router.post("/generate", response_model=schemas.GenerateResult)
def generate(
    day: date | None = None,
    user: User = Depends(require(Permission.CHORES_WRITE)),
    db: Session = Depends(get_db),
):
    family = db.get(Family, user.family_id)
    target = day or services.family_today(family)
    created = services.generate_instances(db, user.family_id, target)
    return {"date": target, "created": created}


@router.get("/kids/{kid_id}/chores", response_model=list[schemas.TodayChore])
def kid_chores(
    kid_id: uuid.UUID,
    day: date | None = None,
    user: User = Depends(require(Permission.CHORES_READ)),
    db: Session = Depends(get_db),
):
    kid = kid_visible_to(db, kid_id, user)
    family = db.get(Family, kid.family_id)
    target = day or services.family_today(family)
    return services.chores_for_kid(db, kid.id, target)


@router.get("/kids/{kid_id}/progress", response_model=schemas.Progress)
def kid_progress(
    kid_id: uuid.UUID,
    day: date | None = None,
    user: User = Depends(require(Permission.CHORES_READ)),
    db: Session = Depends(get_db),
):
    kid = kid_visible_to(db, kid_id, user)
    family = db.get(Family, kid.family_id)
    target = day or services.family_today(family)
    return services.kid_progress(db, kid, target)


@router.post("/instances/{instance_id}/complete", response_model=schemas.InstanceOut)
def complete(
    instance_id: uuid.UUID,
    user: User = Depends(require(Permission.COMPLETIONS_SUBMIT)),
    db: Session = Depends(get_db),
):
    instance, definition = load_instance(db, instance_id, user)
    if definition.assigned_to != user.id:
        raise HTTPException(403, "that chore isn't assigned to you")
    if not services.transition_instance(db, instance.id, "complete"):
        raise HTTPException(409, "chore is not pending")
    db.refresh(instance)
    return instance


@router.post("/instances/{instance_id}/approve", response_model=schemas.InstanceOut)
def approve(
    instance_id: uuid.UUID,
    user: User = Depends(require(Permission.COMPLETIONS_APPROVE)),
    db: Session = Depends(get_db),
):
    instance, _ = load_instance(db, instance_id, user)
    if not services.transition_instance(db, instance.id, "approve"):
        raise HTTPException(409, "chore is not waiting for approval")
    db.refresh(instance)
    return instance


@router.post("/instances/{instance_id}/reject", response_model=schemas.InstanceOut)
def reject(
    instance_id: uuid.UUID,
    user: User = Depends(require(Permission.COMPLETIONS_APPROVE)),
    db: Session = Depends(get_db),
):
    instance, _ = load_instance(db, instance_id, user)
    if not services.transition_instance(db, instance.id, "reject"):
        raise HTTPException(409, "chore is not waiting for approval")
    db.refresh(instance)
    return instance


@router.post("/prize-rules", response_model=schemas.PrizeRuleOut, status_code=201)
def create_prize_rule(
    body: schemas.PrizeRuleCreate,
    user: User = Depends(require(Permission.RULES_WRITE)),
    db: Session = Depends(get_db),
):
    rule = PrizeRule(
        family_id=user.family_id,
        required_points=body.required_points,
        prize=body.prize,
    )
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule