import uuid
from datetime import date, datetime
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class FamilyCreate(BaseModel):
    name: str = Field(min_length=1)
    timezone: str = "America/Los_Angeles"

    @field_validator("timezone")
    @classmethod
    def valid_timezone(cls, v: str) -> str:
        try:
            ZoneInfo(v)
        except (ZoneInfoNotFoundError, ValueError):
            raise ValueError(f"unknown timezone: {v}")
        return v


class FamilyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    timezone: str


class UserCreate(BaseModel):
    family_id: uuid.UUID
    name: str = Field(min_length=1)
    role: Literal["admin", "kid"]


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    family_id: uuid.UUID
    name: str
    role: str


class ChoreCreate(BaseModel):
    assigned_to: uuid.UUID
    title: str = Field(min_length=1)
    recurrence: Literal["daily", "weekly"]
    # Python convention: Monday = 0 ... Sunday = 6 (so Wednesday = 2)
    weekday: int | None = Field(default=None, ge=0, le=6)
    urgent: bool = False
    points: int = Field(default=1, ge=0)

    @model_validator(mode="after")
    def weekday_matches_recurrence(self) -> "ChoreCreate":
        if self.recurrence == "weekly" and self.weekday is None:
            raise ValueError("weekly chores need a weekday")
        if self.recurrence == "daily" and self.weekday is not None:
            raise ValueError("daily chores must not have a weekday")
        return self


class ChoreOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    family_id: uuid.UUID
    assigned_to: uuid.UUID
    title: str
    recurrence: str
    weekday: int | None
    urgent: bool
    points: int


class TodayChore(BaseModel):
    instance_id: uuid.UUID
    definition_id: uuid.UUID
    title: str
    points: int
    urgent: bool
    status: str
    due_date: date


class GenerateResult(BaseModel):
    date: date
    created: int


class InstanceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    status: str
    completed_at: datetime | None


class PrizeRuleCreate(BaseModel):
    required_points: int = Field(gt=0)
    prize: str = Field(min_length=1)


class PrizeRuleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    required_points: int
    prize: str
    active: bool


class PrizeEarned(BaseModel):
    prize: str
    required_points: int


class Progress(BaseModel):
    kid_id: uuid.UUID
    level: int
    total_points: int
    points_into_level: int
    points_per_level: int
    week_start: date
    week_points: int
    prizes_earned: list[PrizeEarned]