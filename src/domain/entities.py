from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from .enums import HabitCategory, HabitType
from .value_objects import HabitGoal


@dataclass
class Habit:
    name: str
    description: str
    category: HabitCategory
    habit_type: HabitType
    user_id: int
    id: UUID
    goal: HabitGoal | None = None
    parent_id: UUID | None = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    children: list['Habit'] = field(default_factory=list)

    def add_subhabit(self, habit: "Habit") -> None:
        if habit.id == self.id:
            raise ValueError("Cannot add habit as its own sub-habit")

        if habit.user_id != self.user_id:
            raise ValueError("Cannot add habit from different user as sub-habit")

        habit.parent_id = self.id
        if habit not in self.children:
            self.children.append(habit)

    def remove_subhabit(self, habit_id: UUID) -> None:
        self.children = [h for h in self.children if h.id != habit_id]

    def is_composite(self) -> bool:
        return len(self.children) > 0

    def get_all_subhabits(self) -> list['Habit']:
        result: list[Habit] = []
        visited: set[UUID] = set()
        self._collect_subhabits(result, visited)
        return result

    def _collect_subhabits(
            self, result: list['Habit'], visited: set[UUID]
    ) -> None:
        for child in self.children:
            if child.id in visited:
                continue

            result.append(child)
            visited.add(child.id)
            child._collect_subhabits(result, visited)

    def __str__(self) -> str:
        return f"Habit(id={self.id}, name='{self.name}', type={self.habit_type.value})"


@dataclass
class HabitLog:
    habit_id: UUID
    date: datetime
    value: float
    id: UUID
    notes: str | None = None
    created_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self) -> None:
        if self.value < 0:
            raise ValueError(f"Value cannot be negative: {self.value}")

    def get_numeric_value(self) -> float:
        return self.value

    def is_boolean_completion(self) -> bool:
        return self.value == 1.0

    def __str__(self) -> str:
        return (
            f"HabitLog(habit_id={self.habit_id}, "
            f"date={self.date}, value={self.value})"
        )
