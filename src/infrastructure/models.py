from datetime import datetime
from typing import Any, Optional
from uuid import UUID as UUID_
from uuid import uuid4

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy import (
    Enum as SQLEnum,
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.dialects.sqlite import CHAR
from sqlalchemy.engine import Dialect
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.types import TypeDecorator

from src.domain.enums import HabitCategory, HabitType


class Base(DeclarativeBase):
    pass


class UUID(TypeDecorator[UUID_]):
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect: Dialect) -> Any:
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(PG_UUID(as_uuid=True))
        return dialect.type_descriptor(CHAR(36))

    def process_bind_param(self, value: Any, dialect: Dialect) -> Any:
        if value is None or dialect.name == 'postgresql':
            return value
        if not isinstance(value, UUID_):
            return str(value)
        return str(value)

    def process_result_value(self, value: Any, _dialect: Dialect) -> UUID_ | None:
        if value is None:
            return value
        if not isinstance(value, UUID_):
            return UUID_(value)
        return value


class HabitModel(Base):
    __tablename__ = "habits"

    id: Mapped[UUID_] = mapped_column(UUID, primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[HabitCategory] = mapped_column(
        SQLEnum(HabitCategory), nullable=False
    )
    habit_type: Mapped[HabitType] = mapped_column(
        SQLEnum(HabitType), nullable=False
    )
    user_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)

    goal_target_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    goal_unit: Mapped[str | None] = mapped_column(String(50), nullable=True)

    parent_id: Mapped[UUID_ | None] = mapped_column(
        UUID, ForeignKey("habits.id"), nullable=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    parent: Mapped[Optional["HabitModel"]] = relationship(
        "HabitModel", remote_side=[id], back_populates="children"
    )
    children: Mapped[list["HabitModel"]] = relationship(
        "HabitModel", back_populates="parent", foreign_keys=[parent_id]
    )
    logs: Mapped[list["HabitLogModel"]] = relationship(
        "HabitLogModel", back_populates="habit", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<HabitModel(id={self.id}, name='{self.name}')>"


class HabitLogModel(Base):
    __tablename__ = "habit_logs"

    id: Mapped[UUID_] = mapped_column(UUID, primary_key=True, default=uuid4)
    habit_id: Mapped[UUID_] = mapped_column(
        UUID, ForeignKey("habits.id"), nullable=False, index=True
    )
    date: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    habit: Mapped["HabitModel"] = relationship("HabitModel", back_populates="logs")

    def __repr__(self) -> str:
        return f"<HabitLogModel(id={self.id}, habit_id={self.habit_id})>"
