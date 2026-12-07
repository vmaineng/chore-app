import uuid
from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Family(Base):
    __tablename__ = "families"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, server_default=text("gen_random_uuid()")
    )
    name: Mapped[str] = mapped_column(Text)
    timezone: Mapped[str] = mapped_column(
        Text, server_default=text("'America/Los_Angeles'")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('admin', 'kid')", name="ck_users_role"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, server_default=text("gen_random_uuid()")
    )
    family_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("families.id", ondelete="CASCADE")
    )
    cognito_sub: Mapped[str] = mapped_column(Text, unique=True)
    name: Mapped[str] = mapped_column(Text)
    role: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class ChoreDefinition(Base):
    __tablename__ = "chore_definitions"
    __table_args__ = (
        CheckConstraint(
            "recurrence IN ('daily', 'weekly')", name="ck_definitions_recurrence"
        ),
        CheckConstraint(
            "weekday BETWEEN 0 AND 6", name="ck_definitions_weekday_range"
        ),
        CheckConstraint("points >= 0", name="ck_definitions_points"),
        CheckConstraint(
            "(recurrence = 'weekly') = (weekday IS NOT NULL)",
            name="ck_definitions_weekday_matches_recurrence",
        ),
        Index(
            "idx_definitions_assigned",
            "assigned_to",
            postgresql_where=text("active"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, server_default=text("gen_random_uuid()")
    )
    family_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("families.id", ondelete="CASCADE")
    )
    assigned_to: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE")
    )
    title: Mapped[str] = mapped_column(Text)
    recurrence: Mapped[str] = mapped_column(Text)
    weekday: Mapped[int | None] = mapped_column(SmallInteger)
    urgent: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    points: Mapped[int] = mapped_column(Integer, server_default=text("1"))
    active: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class ChoreInstance(Base):
    __tablename__ = "chore_instances"
    __table_args__ = (
        UniqueConstraint(
            "definition_id", "due_date", name="uq_instances_definition_date"
        ),
        CheckConstraint(
            "status IN ('pending', 'done', 'approved')", name="ck_instances_status"
        ),
        Index("idx_instances_due_date", "due_date"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, server_default=text("gen_random_uuid()")
    )
    definition_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("chore_definitions.id", ondelete="CASCADE")
    )
    due_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(Text, server_default=text("'pending'"))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class PrizeRule(Base):
    __tablename__ = "prize_rules"
    __table_args__ = (
        CheckConstraint("required_points > 0", name="ck_prize_rules_points"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, server_default=text("gen_random_uuid()")
    )
    family_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("families.id", ondelete="CASCADE")
    )
    required_points: Mapped[int] = mapped_column(Integer)
    prize: Mapped[str] = mapped_column(Text)
    active: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))