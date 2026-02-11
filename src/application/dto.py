from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from src.domain.enums import HabitCategory, HabitType


@dataclass
class HabitGoalDTO:
    target_value: float
    unit: str


@dataclass
class CreateHabitDTO:
    name: str
    description: str
    category: HabitCategory
    habit_type: HabitType
    user_id: int
    goal: HabitGoalDTO | None = None
    parent_id: UUID | None = None


@dataclass
class UpdateHabitDTO:
    name: str | None = None
    description: str | None = None
    category: HabitCategory | None = None
    goal: HabitGoalDTO | None = None


@dataclass
class HabitDTO:
    id: UUID
    name: str
    description: str
    category: HabitCategory
    habit_type: HabitType
    user_id: int
    created_at: datetime
    goal: HabitGoalDTO | None = None
    parent_id: UUID | None = None
    children: list['HabitDTO'] = field(default_factory=list)


@dataclass
class CreateHabitLogDTO:
    habit_id: UUID
    date: datetime
    value: float
    notes: str | None = None


@dataclass
class HabitLogDTO:
    id: UUID
    habit_id: UUID
    date: datetime
    value: float
    created_at: datetime
    notes: str | None = None


@dataclass
class StatisticsDTO:
    habit_id: UUID
    total_logs: int
    current_streak: int
    longest_streak: int
    average_value: float
    completion_rate: float
    last_logged: datetime | None = None
