from datetime import datetime, timedelta
from typing import Any
from uuid import uuid4

import pytest

from src.application.dto import (
    CreateHabitDTO,
    CreateHabitLogDTO,
    HabitGoalDTO,
    UpdateHabitDTO,
)
from src.application.habit_service import HabitService
from src.application.progress_service import ProgressService
from src.application.statistics_service import StatisticsService
from src.domain.entities import Habit
from src.domain.enums import HabitCategory, HabitType


class TestHabitService:
    def test_create_habit(self, habit_service: HabitService) -> None:
        dto = CreateHabitDTO(
            name="Morning Run",
            description="Run 5km every morning",
            category=HabitCategory.FITNESS,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )

        result = habit_service.create_habit(dto)

        assert result.name == "Morning Run"
        assert result.user_id == 1
        assert result.habit_type == HabitType.BOOLEAN

    def test_create_habit_with_goal(self, habit_service: HabitService) -> None:
        goal_dto = HabitGoalDTO(target_value=30.0, unit="minutes")
        dto = CreateHabitDTO(
            name="Meditate",
            description="Daily meditation",
            category=HabitCategory.HEALTH,
            habit_type=HabitType.NUMERIC,
            user_id=1,
            goal=goal_dto,
        )

        result = habit_service.create_habit(dto)

        assert result.goal is not None
        assert result.goal.target_value == 30.0
        assert result.goal.unit == "minutes"

    def test_get_habit(
        self, habit_service: HabitService, habit_repository: Any
    ) -> None:
        habit = Habit(
            id=uuid4(),
            name="Read",
            description="Read daily",
            category=HabitCategory.LEARNING,
            habit_type=HabitType.NUMERIC,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        result = habit_service.get_habit(saved_habit.id)

        assert result is not None
        assert result.id == saved_habit.id
        assert result.name == "Read"

    def test_get_nonexistent_habit(self, habit_service: HabitService) -> None:
        result = habit_service.get_habit(uuid4())
        assert result is None

    def test_get_all_habits(
        self, habit_service: HabitService, habit_repository: Any
    ) -> None:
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
            user_id=1,
        )
        habit_repository.add(habit1)
        habit_repository.add(habit2)

        results = habit_service.get_all_habits(user_id=1)

        assert len(results) == 2

    def test_update_habit(
        self, habit_service: HabitService, habit_repository: Any
    ) -> None:
        habit = Habit(
            id=uuid4(),
            name="Original Name",
            description="Original description",
            category=HabitCategory.HEALTH,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        update_dto = UpdateHabitDTO(
            name="Updated Name",
            description="Updated description",
        )

        result = habit_service.update_habit(saved_habit.id, update_dto)

        assert result.name == "Updated Name"
        assert result.description == "Updated description"

    def test_update_nonexistent_habit(self, habit_service: HabitService) -> None:
        update_dto = UpdateHabitDTO(name="New Name")

        with pytest.raises(ValueError, match="not found"):
            habit_service.update_habit(uuid4(), update_dto)

    def test_delete_habit(
        self, habit_service: HabitService, habit_repository: Any
    ) -> None:
        habit = Habit(
            id=uuid4(),
            name="To Delete",
            description="This will be deleted",
            category=HabitCategory.HEALTH,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        saved_habit = habit_repository.add(habit)

        result = habit_service.delete_habit(saved_habit.id)

        assert result is True
        assert habit_service.get_habit(saved_habit.id) is None

    def test_add_subhabit(
        self, habit_service: HabitService, habit_repository: Any
    ) -> None:
        parent = Habit(
            id=uuid4(),
            name="Morning Routine",
            description="My morning routine",
            category=HabitCategory.LIFESTYLE,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        saved_parent = habit_repository.add(parent)

        child_dto = CreateHabitDTO(
            name="Brush Teeth",
            description="Brush teeth",
            category=HabitCategory.HEALTH,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )

        result = habit_service.add_subhabit(saved_parent.id, child_dto)

        assert result.parent_id == saved_parent.id

    def test_add_subhabit_different_user(
        self, habit_service: HabitService, habit_repository: Any
    ) -> None:
        parent = Habit(
            id=uuid4(),
            name="Routine",
            description="My routine",
            category=HabitCategory.LIFESTYLE,
            habit_type=HabitType.BOOLEAN,
            user_id=1,
        )
        saved_parent = habit_repository.add(parent)

        child_dto = CreateHabitDTO(
            name="Task",
            description="Task",
            category=HabitCategory.PRODUCTIVITY,
            habit_type=HabitType.BOOLEAN,
            user_id=2,
        )

        with pytest.raises(ValueError, match="different user"):
            habit_service.add_subhabit(saved_parent.id, child_dto)


class TestProgressService:
    def test_log_progress(
        self, progress_service: ProgressService, habit_repository: Any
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

        log_dto = CreateHabitLogDTO(
            habit_id=saved_habit.id,
            date=datetime.utcnow(),
            value=1.0,
        )

        result = progress_service.log_progress(log_dto)

        assert result.habit_id == saved_habit.id
        assert result.value == 1.0

    def test_log_progress_with_notes(
        self, progress_service: ProgressService, habit_repository: Any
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

        log_dto = CreateHabitLogDTO(
            habit_id=saved_habit.id,
            date=datetime.utcnow(),
            value=25.0,
            notes="Read an amazing chapter",
        )

        result = progress_service.log_progress(log_dto)

        assert result.notes == "Read an amazing chapter"

    def test_log_progress_invalid_value(
        self, progress_service: ProgressService, habit_repository: Any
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

        log_dto = CreateHabitLogDTO(
            habit_id=saved_habit.id,
            date=datetime.utcnow(),
            value=0.5,
        )

        with pytest.raises(ValueError, match="Invalid value"):
            progress_service.log_progress(log_dto)

    def test_get_logs_by_habit(
        self, progress_service: ProgressService, habit_repository: Any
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

        log_dto1 = CreateHabitLogDTO(
            habit_id=saved_habit.id,
            date=datetime.utcnow(),
            value=1.0,
        )
        log_dto2 = CreateHabitLogDTO(
            habit_id=saved_habit.id,
            date=datetime.utcnow() - timedelta(days=1),
            value=1.0,
        )

        progress_service.log_progress(log_dto1)
        progress_service.log_progress(log_dto2)

        logs = progress_service.get_logs_by_habit(saved_habit.id)

        assert len(logs) == 2


class TestStatisticsService:
    def test_get_statistics_no_logs(
        self, statistics_service: StatisticsService, habit_repository: Any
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

        stats = statistics_service.get_statistics(saved_habit.id)

        assert stats is not None
        assert stats.total_logs == 0
        assert stats.current_streak == 0

    def test_get_statistics_with_logs(
        self,
        statistics_service: StatisticsService,
        progress_service: ProgressService,
        habit_repository: Any,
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

        today = datetime.now()
        for i in range(3):
            log_dto = CreateHabitLogDTO(
                habit_id=saved_habit.id,
                date=today - timedelta(days=i),
                value=1.0,
            )
            progress_service.log_progress(log_dto)

        stats = statistics_service.get_statistics(saved_habit.id)

        assert stats is not None
        assert stats.total_logs == 3
        assert stats.current_streak == 3
        assert stats.completion_rate == 100.0

    def test_get_statistics_nonexistent_habit(
        self, statistics_service: StatisticsService
    ) -> None:
        stats = statistics_service.get_statistics(uuid4())
        assert stats is None
