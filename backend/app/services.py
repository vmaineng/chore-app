import uuid
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.models import ChoreDefinition, ChoreInstance, Family, PrizeRule, User

POINTS_PER_LEVEL = 10

# action -> (required current status, new status, SQL for completed_at)
TRANSITIONS: dict[str, tuple[str, str, str]] = {
    "complete": ("pending", "done", "now()"),
    "approve": ("done", "approved", "completed_at"),
    "reject": ("done", "pending", "NULL"),
}


def family_today(family: Family) -> date:
    """Today's date in the family's own timezone (not the server's)."""
    return datetime.now(ZoneInfo(family.timezone)).date()


def week_start(day: date) -> date:
    """Monday of the week containing `day`."""
    return day - timedelta(days=day.weekday())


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


def transition_instance(db: Session, instance_id: uuid.UUID, action: str) -> bool:
    """Atomically move an instance to its next status. The WHERE clause checks the
    current status, so double-taps and races can't apply the same step twice.
    Returns False if the instance wasn't in the expected status."""
    from_status, to_status, completed_expr = TRANSITIONS[action]
    result = db.execute(
        # completed_expr comes from the constant table above, never from user input
        text(
            f"""
            UPDATE chore_instances
            SET status = :to_status, completed_at = {completed_expr}
            WHERE id = :id AND status = :from_status
            """
        ),
        {"id": instance_id, "from_status": from_status, "to_status": to_status},
    )
    db.commit()
    return result.rowcount == 1


def kid_progress(db: Session, kid: User, day: date) -> dict:
    start = week_start(day)
    end = start + timedelta(days=6)
    row = db.execute(
        text(
            """
            SELECT
              COALESCE(SUM(d.points), 0) AS total,
              COALESCE(SUM(d.points) FILTER (
                WHERE i.due_date BETWEEN :week_start AND :week_end
              ), 0) AS week
            FROM chore_instances i
            JOIN chore_definitions d ON d.id = i.definition_id
            WHERE d.assigned_to = :kid_id AND i.status = 'approved'
            """
        ),
        {"kid_id": kid.id, "week_start": start, "week_end": end},
    ).one()
    total, week = int(row.total), int(row.week)

    rules = db.scalars(
        select(PrizeRule)
        .where(PrizeRule.family_id == kid.family_id)
        .where(PrizeRule.active)
        .where(PrizeRule.required_points <= week)
        .order_by(PrizeRule.required_points)
    ).all()

    return {
        "kid_id": kid.id,
        "level": total // POINTS_PER_LEVEL + 1,
        "total_points": total,
        "points_into_level": total % POINTS_PER_LEVEL,
        "points_per_level": POINTS_PER_LEVEL,
        "week_start": start,
        "week_points": week,
        "prizes_earned": [
            {"prize": r.prize, "required_points": r.required_points} for r in rules
        ],
    }