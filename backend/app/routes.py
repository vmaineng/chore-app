import uuid
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import schemas, services
from app.db import get_db
from app.models import ChoreDefinition, Family, User

router = APIRouter()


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


@router.post("/chores", response_model=schemas.ChoreOut, status_code=201)
def create_chore(body: schemas.ChoreCreate, db: Session = Depends(get_db)):
    kid = db.get(User, body.assigned_to)
    if kid is None or kid.family_id != body.family_id or kid.role != "kid":
        raise HTTPException(400, "assigned_to must be a kid in this family")
    chore = ChoreDefinition(**body.model_dump())
    db.add(chore)
    db.commit()
    db.refresh(chore)
    return chore


@router.post("/families/{family_id}/generate", response_model=schemas.GenerateResult)
def generate(
    family_id: uuid.UUID,
    day: date | None = None,
    db: Session = Depends(get_db),
):
    family = db.get(Family, family_id)
    if family is None:
        raise HTTPException(404, "family not found")
    target = day or services.family_today(family)
    created = services.generate_instances(db, family_id, target)
    return {"date": target, "created": created}


@router.get("/kids/{kid_id}/chores", response_model=list[schemas.TodayChore])
def kid_chores(
    kid_id: uuid.UUID,
    day: date | None = None,
    db: Session = Depends(get_db),
):
    kid = db.get(User, kid_id)
    if kid is None or kid.role != "kid":
        raise HTTPException(404, "kid not found")
    family = db.get(Family, kid.family_id)
    target = day or services.family_today(family)
    return services.chores_for_kid(db, kid_id, target)