from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from src.domain.enums import HabitCategory, HabitType


class HabitGoalSchema(BaseModel):
    target_value: float = Field(..., gt=0, description="Target value for the habit")
    unit: str = Field(
        ..., min_length=1, max_length=50, description="Unit of measurement"
    )


class CreateHabitRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=1, max_length=1000)
    category: HabitCategory
    habit_type: HabitType
    user_id: int = Field(..., gt=0)
    goal: HabitGoalSchema | None = None
    parent_id: UUID | None = None


class UpdateHabitRequest(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = Field(None, min_length=1, max_length=1000)
    category: HabitCategory | None = None
    goal: HabitGoalSchema | None = None


class HabitResponse(BaseModel):
    id: UUID
    name: str
    description: str
    category: HabitCategory
    habit_type: HabitType
    user_id: int
    created_at: datetime
    goal: HabitGoalSchema | None = None
    parent_id: UUID | None = None
    children: list['HabitResponse'] = []

    class Config:
        from_attributes = True


class CreateLogRequest(BaseModel):
    habit_id: UUID
    date: datetime
    value: float = Field(..., ge=0)
    notes: str | None = Field(None, max_length=500)

    @field_validator('value')
    @classmethod
    def validate_value(cls, v: float) -> float:
        if v < 0:
            raise ValueError('Value cannot be negative')
        return v


class LogResponse(BaseModel):
    id: UUID
    habit_id: UUID
    date: datetime
    value: float
    created_at: datetime
    notes: str | None = None

    class Config:
        from_attributes = True


class StatisticsResponse(BaseModel):
    habit_id: UUID
    total_logs: int
    current_streak: int
    longest_streak: int
    average_value: float
    completion_rate: float
    last_logged: datetime | None = None

    class Config:
        from_attributes = True


class MessageResponse(BaseModel):
    message: str


class ErrorResponse(BaseModel):
    detail: str
