import uuid
from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.models import ChoreDefinition, ChoreInstance, Family


def family_today(family: Family) -> date:
    """Today's date in the family's own timezone (not the server's)."""
    return datetime.now(ZoneInfo(family.timezone)).date()


def generate_instances(db: Session, family_id: uuid.UUID, day: date) -> int:
    """Create the chore instances due on `day`. Safe to run repeatedly:
    the UNIQUE (definition_id, due_date) constraint makes re-runs a no-op."""
    result = db.execute(
        text(
            """
            INSERT INTO chore_instances (definition_id, due_date)
            SELECT id, :day
            FROM chore_definitions
            WHERE family_id = :family_id
              AND active
              AND (
                    recurrence = 'daily'
                 OR (recurrence = 'weekly' AND weekday = :wd)
              )
            ON CONFLICT (definition_id, due_date) DO NOTHING
            """
        ),
        {"day": day, "family_id": family_id, "wd": day.weekday()},
    )
    db.commit()
    return result.rowcount


def chores_for_kid(db: Session, kid_id: uuid.UUID, day: date) -> list[dict]:
    stmt = (
        select(
            ChoreInstance.id.label("instance_id"),
            ChoreDefinition.id.label("definition_id"),
            ChoreDefinition.title,
            ChoreDefinition.points,
            ChoreDefinition.urgent,
            ChoreInstance.status,
            ChoreInstance.due_date,
        )
        .join(ChoreDefinition, ChoreDefinition.id == ChoreInstance.definition_id)
        .where(ChoreDefinition.assigned_to == kid_id)
        .where(ChoreInstance.due_date == day)
        .order_by(ChoreDefinition.urgent.desc(), ChoreDefinition.title)
    )
    return [dict(row._mapping) for row in db.execute(stmt)]