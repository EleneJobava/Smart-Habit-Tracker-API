from abc import abstractmethod
from datetime import date
from uuid import UUID

from src.domain.entities import HabitLog

from .base_repository import BaseRepository


class ProgressRepository(BaseRepository[HabitLog]):

    @abstractmethod
    def get_by_habit_id(self, habit_id: UUID) -> list[HabitLog]:
        pass

    @abstractmethod
    def get_by_habit_and_date_range(
        self, habit_id: UUID, start_date: date, end_date: date
    ) -> list[HabitLog]:
        pass

    @abstractmethod
    def get_by_habit_and_date(
        self, habit_id: UUID, log_date: date
    ) -> HabitLog | None:
        pass

    @abstractmethod
    def get_latest_log(self, habit_id: UUID) -> HabitLog | None:
        pass

    @abstractmethod
    def delete_by_habit_id(self, habit_id: UUID) -> int:
        pass
