from datetime import datetime, timedelta
from uuid import uuid4

import pytest

from src.domain.entities import Habit, HabitLog
from src.domain.enums import HabitCategory, HabitType
from src.domain.value_objects import HabitGoal
from src.infrastructure.habit_repository_impl import SQLAlchemyHabitRepository
from src.infrastructure.progress_repository_impl import (
    SQLAlchemyProgressRepository,
)


class TestHabitRepository:
    def test_add_habit(self, habit_repository: SQLAlchemyHabitRepository) -> None:
        habit = Habit(
            id=uuid4(),
            name="Morning Run",
            description="Run 5km every morning",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )

        result = habit_repository.add(habit)

        assert result.id == habit.id
        assert result.name == "Morning Run"
        assert result.user_id == 1

    def test_add_habit_with_goal(
        self, habit_repository: SQLAlchemyHabitRepository
    ) -> None:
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

        result = habit_repository.add(habit)

        assert result.goal is not None
        assert result.goal.target_value == 30.0
        assert result.goal.unit == "minutes"

    def test_get_by_id(self, habit_repository: SQLAlchemyHabitRepository) -> None:
        habit = Habit(
            id=uuid4(),
            name="Read",
            description="Daily reading",
            category=HabitCategory.LEARNING,
            habit_type=HabitType.NUMERIC,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        result = habit_repository.get_by_id(saved_habit.id)

        assert result is not None
        assert result.id == saved_habit.id
        assert result.name == "Read"

    def test_get_by_id_nonexistent(
        self, habit_repository: SQLAlchemyHabitRepository
    ) -> None:
        result = habit_repository.get_by_id(uuid4())
        assert result is None

    def test_get_all(self, habit_repository: SQLAlchemyHabitRepository) -> None:
        habit1 = Habit(
            id=uuid4(),
            name="Habit 1",
            description="First habit",
            category=HabitCategory.HEALTH,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        habit2 = Habit(
            id=uuid4(),
            name="Habit 2",
            description="Second habit",
            category=HabitCategory.LEARNING,
            habit_type=HabitType.NUMERIC,
            user_id=2,
        )

        habit_repository.add(habit1)
        habit_repository.add(habit2)

        results = habit_repository.get_all()

        assert len(results) == 2

    def test_update_habit(self, habit_repository: SQLAlchemyHabitRepository) -> None:
        habit = Habit(
            id=uuid4(),
            name="Original Name",
            description="Original description",
            category=HabitCategory.HEALTH,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        saved_habit.name = "Updated Name"
        saved_habit.description = "Updated description"

        result = habit_repository.update(saved_habit)

        assert result.name == "Updated Name"
        assert result.description == "Updated description"

    def test_update_habit_with_goal(
        self, habit_repository: SQLAlchemyHabitRepository
    ) -> None:
        habit = Habit(
            id=uuid4(),
            name="Exercise",
            description="Daily exercise",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.NUMERIC,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        new_goal = HabitGoal(target_value=60.0, unit="minutes")
        saved_habit.goal = new_goal

        result = habit_repository.update(saved_habit)

        assert result.goal is not None
        assert result.goal.target_value == 60.0

    def test_update_nonexistent_habit(
        self, habit_repository: SQLAlchemyHabitRepository
    ) -> None:
        habit = Habit(
            id=uuid4(),
            name="Nonexistent",
            description="Does not exist",
            category=HabitCategory.HEALTH,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )

        with pytest.raises(ValueError, match="not found"):
            habit_repository.update(habit)

    def test_delete_habit(self, habit_repository: SQLAlchemyHabitRepository) -> None:
        habit = Habit(
            id=uuid4(),
            name="To Delete",
            description="This will be deleted",
            category=HabitCategory.HEALTH,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        result = habit_repository.delete(saved_habit.id)

        assert result is True
        assert habit_repository.get_by_id(saved_habit.id) is None

    def test_delete_nonexistent_habit(
        self, habit_repository: SQLAlchemyHabitRepository
    ) -> None:
        result = habit_repository.delete(uuid4())
        assert result is False

    def test_exists(self, habit_repository: SQLAlchemyHabitRepository) -> None:
        habit = Habit(
            id=uuid4(),
            name="Test",
            description="Test habit",
            category=HabitCategory.HEALTH,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        assert habit_repository.exists(saved_habit.id) is True
        assert habit_repository.exists(uuid4()) is False

    def test_get_by_user_id(
        self, habit_repository: SQLAlchemyHabitRepository
    ) -> None:
        habit1 = Habit(
            id=uuid4(),
            name="User 1 Habit 1",
            description="First habit for user 1",
            category=HabitCategory.HEALTH,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        habit2 = Habit(
            id=uuid4(),
            name="User 1 Habit 2",
            description="Second habit for user 1",
            category=HabitCategory.LEARNING,
            habit_type=HabitType.NUMERIC,
            user_id=1,
        )
        habit3 = Habit(
            id=uuid4(),
            name="User 2 Habit",
            description="Habit for user 2",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.BOOLEAN,
            user_id=2,
        )

        habit_repository.add(habit1)
        habit_repository.add(habit2)
        habit_repository.add(habit3)

        results = habit_repository.get_by_user_id(1)

        assert len(results) == 2
        assert all(h.user_id == 1 for h in results)

    def test_get_root_habits_by_user(
        self, habit_repository: SQLAlchemyHabitRepository
    ) -> None:
        parent = Habit(
            id=uuid4(),
            name="Parent Habit",
            description="This is a parent",
            category=HabitCategory.LIFESTYLE,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        child = Habit(
            id=uuid4(),
            name="Child Habit",
            description="This is a child",
            category=HabitCategory.HEALTH,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
            parent_id=parent.id,
        )
        standalone = Habit(
            id=uuid4(),
            name="Standalone Habit",
            description="This is standalone",
            category=HabitCategory.LEARNING,
            habit_type=HabitType.NUMERIC,
            user_id=1,
        )

        habit_repository.add(parent)
        habit_repository.add(child)
        habit_repository.add(standalone)

        results = habit_repository.get_root_habits_by_user(1)

        assert len(results) == 2
        assert all(h.parent_id is None for h in results)

    def test_get_subhabits(
        self, habit_repository: SQLAlchemyHabitRepository
    ) -> None:
        parent = Habit(
            id=uuid4(),
            name="Parent",
            description="Parent habit",
            category=HabitCategory.LIFESTYLE,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        child1 = Habit(
            id=uuid4(),
            name="Child 1",
            description="First child",
            category=HabitCategory.HEALTH,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
            parent_id=parent.id,
        )
        child2 = Habit(
            id=uuid4(),
            name="Child 2",
            description="Second child",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
            parent_id=parent.id,
        )

        saved_parent = habit_repository.add(parent)
        habit_repository.add(child1)
        habit_repository.add(child2)

        results = habit_repository.get_subhabits(saved_parent.id)

        assert len(results) == 2
        assert all(h.parent_id == saved_parent.id for h in results)

    def test_get_habit_with_children(
        self, habit_repository: SQLAlchemyHabitRepository
    ) -> None:
        parent = Habit(
            id=uuid4(),
            name="Parent",
            description="Parent habit",
            category=HabitCategory.LIFESTYLE,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        child1 = Habit(
            id=uuid4(),
            name="Child 1",
            description="First child",
            category=HabitCategory.HEALTH,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
            parent_id=parent.id,
        )
        child2 = Habit(
            id=uuid4(),
            name="Child 2",
            description="Second child",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
            parent_id=parent.id,
        )

        saved_parent = habit_repository.add(parent)
        habit_repository.add(child1)
        habit_repository.add(child2)

        result = habit_repository.get_habit_with_children(saved_parent.id)

        assert result is not None
        assert len(result.children) == 2
        assert result.children[0].parent_id == saved_parent.id

    def test_get_habit_with_children_nonexistent(
        self, habit_repository: SQLAlchemyHabitRepository
    ) -> None:
        result = habit_repository.get_habit_with_children(uuid4())
        assert result is None


class TestProgressRepository:
    def test_add_log(
        self,
        progress_repository: SQLAlchemyProgressRepository,
        habit_repository: SQLAlchemyHabitRepository,
    ) -> None:
        habit = Habit(
            id=uuid4(),
            name="Exercise",
            description="Daily exercise",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        log = HabitLog(
            id=uuid4(),
            habit_id=saved_habit.id,
            date=datetime.utcnow(),
            value=1.0,
        )

        result = progress_repository.add(log)

        assert result.id == log.id
        assert result.habit_id == saved_habit.id
        assert result.value == 1.0

    def test_add_log_with_notes(
        self,
        progress_repository: SQLAlchemyProgressRepository,
        habit_repository: SQLAlchemyHabitRepository,
    ) -> None:
        habit = Habit(
            id=uuid4(),
            name="Read",
            description="Daily reading",
            category=HabitCategory.LEARNING,
            habit_type=HabitType.NUMERIC,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        log = HabitLog(
            id=uuid4(),
            habit_id=saved_habit.id,
            date=datetime.utcnow(),
            value=25.0,
            notes="Read an amazing chapter",
        )

        result = progress_repository.add(log)

        assert result.notes == "Read an amazing chapter"

    def test_get_by_id(
        self,
        progress_repository: SQLAlchemyProgressRepository,
        habit_repository: SQLAlchemyHabitRepository,
    ) -> None:
        habit = Habit(
            id=uuid4(),
            name="Exercise",
            description="Daily exercise",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        log = HabitLog(
            id=uuid4(),
            habit_id=saved_habit.id,
            date=datetime.utcnow(),
            value=1.0,
        )
        saved_log = progress_repository.add(log)

        result = progress_repository.get_by_id(saved_log.id)

        assert result is not None
        assert result.id == saved_log.id

    def test_get_by_id_nonexistent(
        self, progress_repository: SQLAlchemyProgressRepository
    ) -> None:
        result = progress_repository.get_by_id(uuid4())
        assert result is None

    def test_get_all(
        self,
        progress_repository: SQLAlchemyProgressRepository,
        habit_repository: SQLAlchemyHabitRepository,
    ) -> None:
        habit = Habit(
            id=uuid4(),
            name="Exercise",
            description="Daily exercise",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        log1 = HabitLog(
            id=uuid4(),
            habit_id=saved_habit.id,
            date=datetime.utcnow(),
            value=1.0,
        )
        log2 = HabitLog(
            id=uuid4(),
            habit_id=saved_habit.id,
            date=datetime.utcnow() - timedelta(days=1),
            value=1.0,
        )

        progress_repository.add(log1)
        progress_repository.add(log2)

        results = progress_repository.get_all()

        assert len(results) == 2

    def test_update_log(
        self,
        progress_repository: SQLAlchemyProgressRepository,
        habit_repository: SQLAlchemyHabitRepository,
    ) -> None:
        habit = Habit(
            id=uuid4(),
            name="Exercise",
            description="Daily exercise",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.NUMERIC,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        log = HabitLog(
            id=uuid4(),
            habit_id=saved_habit.id,
            date=datetime.utcnow(),
            value=30.0,
        )
        saved_log = progress_repository.add(log)

        saved_log.value = 45.0
        saved_log.notes = "Updated notes"

        result = progress_repository.update(saved_log)

        assert result.value == 45.0
        assert result.notes == "Updated notes"

    def test_update_nonexistent_log(
        self, progress_repository: SQLAlchemyProgressRepository
    ) -> None:
        log = HabitLog(
            id=uuid4(),
            habit_id=uuid4(),
            date=datetime.utcnow(),
            value=1.0,
        )

        with pytest.raises(ValueError, match="not found"):
            progress_repository.update(log)

    def test_delete_log(
        self,
        progress_repository: SQLAlchemyProgressRepository,
        habit_repository: SQLAlchemyHabitRepository,
    ) -> None:
        habit = Habit(
            id=uuid4(),
            name="Exercise",
            description="Daily exercise",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        log = HabitLog(
            id=uuid4(),
            habit_id=saved_habit.id,
            date=datetime.utcnow(),
            value=1.0,
        )
        saved_log = progress_repository.add(log)

        result = progress_repository.delete(saved_log.id)

        assert result is True
        assert progress_repository.get_by_id(saved_log.id) is None

    def test_delete_nonexistent_log(
        self, progress_repository: SQLAlchemyProgressRepository
    ) -> None:
        result = progress_repository.delete(uuid4())
        assert result is False

    def test_exists(
        self,
        progress_repository: SQLAlchemyProgressRepository,
        habit_repository: SQLAlchemyHabitRepository,
    ) -> None:
        habit = Habit(
            id=uuid4(),
            name="Exercise",
            description="Daily exercise",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        log = HabitLog(
            id=uuid4(),
            habit_id=saved_habit.id,
            date=datetime.utcnow(),
            value=1.0,
        )
        saved_log = progress_repository.add(log)

        assert progress_repository.exists(saved_log.id) is True
        assert progress_repository.exists(uuid4()) is False

    def test_get_by_habit_id(
        self,
        progress_repository: SQLAlchemyProgressRepository,
        habit_repository: SQLAlchemyHabitRepository,
    ) -> None:
        habit1 = Habit(
            id=uuid4(),
            name="Exercise",
            description="Daily exercise",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        habit2 = Habit(
            id=uuid4(),
            name="Read",
            description="Daily reading",
            category=HabitCategory.LEARNING,
            habit_type=HabitType.NUMERIC,
            user_id=1,
        )
        saved_habit1 = habit_repository.add(habit1)
        saved_habit2 = habit_repository.add(habit2)

        log1 = HabitLog(
            id=uuid4(),
            habit_id=saved_habit1.id,
            date=datetime.utcnow(),
            value=1.0,
        )
        log2 = HabitLog(
            id=uuid4(),
            habit_id=saved_habit1.id,
            date=datetime.utcnow() - timedelta(days=1),
            value=1.0,
        )
        log3 = HabitLog(
            id=uuid4(),
            habit_id=saved_habit2.id,
            date=datetime.utcnow(),
            value=20.0,
        )

        progress_repository.add(log1)
        progress_repository.add(log2)
        progress_repository.add(log3)

        results = progress_repository.get_by_habit_id(saved_habit1.id)

        assert len(results) == 2
        assert all(log.habit_id == saved_habit1.id for log in results)

    def test_get_by_habit_and_date_range(
        self,
        progress_repository: SQLAlchemyProgressRepository,
        habit_repository: SQLAlchemyHabitRepository,
    ) -> None:
        habit = Habit(
            id=uuid4(),
            name="Exercise",
            description="Daily exercise",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        today = datetime.utcnow()
        log1 = HabitLog(
            id=uuid4(),
            habit_id=saved_habit.id,
            date=today,
            value=1.0,
        )
        log2 = HabitLog(
            id=uuid4(),
            habit_id=saved_habit.id,
            date=today - timedelta(days=5),
            value=1.0,
        )
        log3 = HabitLog(
            id=uuid4(),
            habit_id=saved_habit.id,
            date=today - timedelta(days=10),
            value=1.0,
        )

        progress_repository.add(log1)
        progress_repository.add(log2)
        progress_repository.add(log3)

        start_date = (today - timedelta(days=7)).date()
        end_date = today.date()

        results = progress_repository.get_by_habit_and_date_range(
            saved_habit.id, start_date, end_date
        )

        assert len(results) == 2

    def test_get_by_habit_and_date(
        self,
        progress_repository: SQLAlchemyProgressRepository,
        habit_repository: SQLAlchemyHabitRepository,
    ) -> None:
        habit = Habit(
            id=uuid4(),
            name="Exercise",
            description="Daily exercise",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        today = datetime.utcnow()
        log = HabitLog(
            id=uuid4(),
            habit_id=saved_habit.id,
            date=today,
            value=1.0,
        )
        progress_repository.add(log)

        result = progress_repository.get_by_habit_and_date(
            saved_habit.id, today.date()
        )

        assert result is not None
        assert result.habit_id == saved_habit.id

    def test_get_by_habit_and_date_not_found(
        self,
        progress_repository: SQLAlchemyProgressRepository,
        habit_repository: SQLAlchemyHabitRepository,
    ) -> None:
        habit = Habit(
            id=uuid4(),
            name="Exercise",
            description="Daily exercise",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        result = progress_repository.get_by_habit_and_date(
            saved_habit.id, datetime.utcnow().date()
        )

        assert result is None

    def test_get_latest_log(
        self,
        progress_repository: SQLAlchemyProgressRepository,
        habit_repository: SQLAlchemyHabitRepository,
    ) -> None:
        habit = Habit(
            id=uuid4(),
            name="Exercise",
            description="Daily exercise",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        today = datetime.utcnow()
        log1 = HabitLog(
            id=uuid4(),
            habit_id=saved_habit.id,
            date=today - timedelta(days=5),
            value=1.0,
        )
        log2 = HabitLog(
            id=uuid4(),
            habit_id=saved_habit.id,
            date=today,
            value=1.0,
        )
        log3 = HabitLog(
            id=uuid4(),
            habit_id=saved_habit.id,
            date=today - timedelta(days=2),
            value=1.0,
        )

        progress_repository.add(log1)
        progress_repository.add(log2)
        progress_repository.add(log3)

        result = progress_repository.get_latest_log(saved_habit.id)

        assert result is not None
        assert result.id == log2.id

    def test_get_latest_log_no_logs(
        self,
        progress_repository: SQLAlchemyProgressRepository,
        habit_repository: SQLAlchemyHabitRepository,
    ) -> None:
        habit = Habit(
            id=uuid4(),
            name="Exercise",
            description="Daily exercise",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        result = progress_repository.get_latest_log(saved_habit.id)

        assert result is None

    def test_delete_by_habit_id(
        self,
        progress_repository: SQLAlchemyProgressRepository,
        habit_repository: SQLAlchemyHabitRepository,
    ) -> None:
        habit = Habit(
            id=uuid4(),
            name="Exercise",
            description="Daily exercise",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        log1 = HabitLog(
            id=uuid4(),
            habit_id=saved_habit.id,
            date=datetime.utcnow(),
            value=1.0,
        )
        log2 = HabitLog(
            id=uuid4(),
            habit_id=saved_habit.id,
            date=datetime.utcnow() - timedelta(days=1),
            value=1.0,
        )

        progress_repository.add(log1)
        progress_repository.add(log2)

        count = progress_repository.delete_by_habit_id(saved_habit.id)

        assert count == 2
        assert len(progress_repository.get_by_habit_id(saved_habit.id)) == 0
