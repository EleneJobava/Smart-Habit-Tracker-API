from datetime import date
from uuid import UUID, uuid4

from src.application.dto import CreateHabitLogDTO, HabitLogDTO
from src.domain.entities import HabitLog
from src.domain.enums import HabitType
from src.domain.repositories.habit_repository import HabitRepository
from src.domain.repositories.progress_repository import ProgressRepository
from src.strategies.habit_type_strategy import HabitTypeStrategy


class ProgressService:
    def __init__(
        self,
        progress_repository: ProgressRepository,
        habit_repository: HabitRepository,
        strategies: dict[HabitType, HabitTypeStrategy],
    ) -> None:
        self.progress_repository = progress_repository
        self.habit_repository = habit_repository
        self.strategies = strategies

    def log_progress(self, dto: CreateHabitLogDTO) -> HabitLogDTO:
        habit = self.habit_repository.get_by_id(dto.habit_id)
        if not habit:
            raise ValueError(f"Habit with id {dto.habit_id} not found")

        strategy = self.strategies.get(habit.habit_type)
        if not strategy:
            raise ValueError(f"No strategy found for habit type {habit.habit_type}")

        if not strategy.validate_value(dto.value):
            raise ValueError(
                f"Invalid value {dto.value} for habit type {habit.habit_type}"
            )

        log = HabitLog(
            id=uuid4(),
            habit_id=dto.habit_id,
            date=dto.date,
            value=dto.value,
            notes=dto.notes,
        )

        saved_log = self.progress_repository.add(log)
        return self._entity_to_dto(saved_log)

    def get_logs_by_habit(self, habit_id: UUID) -> list[HabitLogDTO]:
        logs = self.progress_repository.get_by_habit_id(habit_id)
        return [self._entity_to_dto(log) for log in logs]

    def get_logs_by_date_range(
        self,
        habit_id: UUID,
        start_date: date,
        end_date: date,
    ) -> list[HabitLogDTO]:
        logs = self.progress_repository.get_by_habit_and_date_range(
            habit_id, start_date, end_date
        )
        return [self._entity_to_dto(log) for log in logs]

    def get_log_by_date(
        self, habit_id: UUID, log_date: date
    ) -> HabitLogDTO | None:
        log = self.progress_repository.get_by_habit_and_date(habit_id, log_date)
        return self._entity_to_dto(log) if log else None

    def delete_log(self, log_id: UUID) -> bool:
        return self.progress_repository.delete(log_id)

    def _entity_to_dto(self, log: HabitLog) -> HabitLogDTO:
        return HabitLogDTO(
            id=log.id,
            habit_id=log.habit_id,
            date=log.date,
            value=log.value,
            notes=log.notes,
            created_at=log.created_at,
        )
