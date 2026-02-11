from datetime import datetime
from uuid import uuid4

import pytest

from src.domain.entities import Habit, HabitLog
from src.domain.enums import HabitCategory, HabitType
from src.domain.value_objects import HabitGoal


class TestHabit:
    def test_create_habit(self) -> None:
        habit = Habit(
            id=uuid4(),
            name="Exercise",
            description="Daily exercise",
            category=HabitCategory.HEALTH,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        assert habit.name == "Exercise"
        assert habit.user_id == 1
        assert habit.habit_type == HabitType.BOOLEAN

    def test_habit_with_goal(self) -> None:
        goal = HabitGoal(target_value=30.0, unit="minutes")
        habit = Habit(
            id=uuid4(),
            name="Meditate",
            description="Daily meditation",
            category=HabitCategory.HEALTH,
            habit_type=HabitType.NUMERIC,
            user_id=1,
            goal=goal,
        )
        assert habit.goal == goal
        assert habit.goal.target_value == 30.0

    def test_add_subhabit(self) -> None:
        parent = Habit(
            id=uuid4(),
            name="Morning Routine",
            description="My morning routine",
            category=HabitCategory.LIFESTYLE,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        child = Habit(
            id=uuid4(),
            name="Brush Teeth",
            description="Brush teeth",
            category=HabitCategory.HEALTH,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )

        parent.add_subhabit(child)

        assert len(parent.children) == 1
        assert child in parent.children
        assert child.parent_id == parent.id

    def test_cannot_add_self_as_subhabit(self) -> None:
        habit = Habit(
            id=uuid4(),
            name="Exercise",
            description="Daily exercise",
            category=HabitCategory.HEALTH,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )

        with pytest.raises(ValueError, match="Cannot add habit as its own sub-habit"):
            habit.add_subhabit(habit)

    def test_cannot_add_subhabit_from_different_user(self) -> None:
        parent = Habit(
            id=uuid4(),
            name="Routine",
            description="My routine",
            category=HabitCategory.LIFESTYLE,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        child = Habit(
            id=uuid4(),
            name="Task",
            description="Some task",
            category=HabitCategory.PRODUCTIVITY,
            habit_type=HabitType.BOOLEAN,
            user_id=2,
        )

        with pytest.raises(ValueError, match="Cannot add habit from different user"):
            parent.add_subhabit(child)

    def test_remove_subhabit(self) -> None:
        parent = Habit(
            id=uuid4(),
            name="Routine",
            description="My routine",
            category=HabitCategory.LIFESTYLE,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        child = Habit(
            id=uuid4(),
            name="Task",
            description="Some task",
            category=HabitCategory.PRODUCTIVITY,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )

        parent.add_subhabit(child)
        assert len(parent.children) == 1

        parent.remove_subhabit(child.id)
        assert len(parent.children) == 0

    def test_is_composite(self) -> None:
        parent = Habit(
            id=uuid4(),
            name="Routine",
            description="My routine",
            category=HabitCategory.LIFESTYLE,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        assert not parent.is_composite()

        child = Habit(
            id=uuid4(),
            name="Task",
            description="Some task",
            category=HabitCategory.PRODUCTIVITY,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        parent.add_subhabit(child)
        assert parent.is_composite()


class TestHabitLog:
    def test_create_habit_log(self) -> None:
        log = HabitLog(
            id=uuid4(),
            habit_id=uuid4(),
            date=datetime.utcnow(),
            value=1.0,
        )
        assert log.value == 1.0
        assert log.notes is None

    def test_habit_log_with_notes(self) -> None:
        log = HabitLog(
            id=uuid4(),
            habit_id=uuid4(),
            date=datetime.utcnow(),
            value=25.0,
            notes="Felt great today",
        )
        assert log.value == 25.0
        assert log.notes == "Felt great today"

    def test_negative_value_raises_error(self) -> None:
        with pytest.raises(ValueError, match="Value cannot be negative"):
            HabitLog(
                id=uuid4(),
                habit_id=uuid4(),
                date=datetime.utcnow(),
                value=-5.0,
            )

    def test_get_numeric_value(self) -> None:
        log = HabitLog(
            id=uuid4(),
            habit_id=uuid4(),
            date=datetime.utcnow(),
            value=42.5,
        )
        assert log.get_numeric_value() == 42.5

    def test_is_boolean_completion(self) -> None:
        log_complete = HabitLog(
            id=uuid4(),
            habit_id=uuid4(),
            date=datetime.utcnow(),
            value=1.0,
        )
        assert log_complete.is_boolean_completion()

        log_incomplete = HabitLog(
            id=uuid4(),
            habit_id=uuid4(),
            date=datetime.utcnow(),
            value=0.0,
        )
        assert not log_incomplete.is_boolean_completion()
