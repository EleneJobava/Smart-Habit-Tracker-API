from abc import abstractmethod
from uuid import UUID

from src.domain.entities import Habit

from .base_repository import BaseRepository


class HabitRepository(BaseRepository[Habit]):

    @abstractmethod
    def get_by_user_id(self, user_id: int) -> list[Habit]:
        pass

    @abstractmethod
    def get_root_habits_by_user(self, user_id: int) -> list[Habit]:
        pass

    @abstractmethod
    def get_subhabits(self, parent_id: UUID) -> list[Habit]:
        pass

    @abstractmethod
    def get_habit_with_children(self, habit_id: UUID) -> Habit | None:
        pass
