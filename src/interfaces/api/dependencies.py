from collections.abc import Generator

from sqlalchemy.orm import Session

from src.application.habit_service import HabitService
from src.application.progress_service import ProgressService
from src.application.statistics_service import StatisticsService
from src.domain.enums import HabitType
from src.infrastructure.database import get_db
from src.infrastructure.habit_repository_impl import SQLAlchemyHabitRepository
from src.infrastructure.progress_repository_impl import (
    SQLAlchemyProgressRepository,
)
from src.strategies.boolean_strategy import BooleanStrategy
from src.strategies.habit_type_strategy import HabitTypeStrategy
from src.strategies.numeric_strategy import NumericStrategy


def get_database() -> Generator[Session]:
    yield from get_db()


def get_strategies() -> dict[HabitType, HabitTypeStrategy]:
    return {
        HabitType.BOOLEAN: BooleanStrategy(),
        HabitType.NUMERIC: NumericStrategy(),
    }


def get_habit_repository(db: Session) -> SQLAlchemyHabitRepository:
    return SQLAlchemyHabitRepository(db)


def get_progress_repository(db: Session) -> SQLAlchemyProgressRepository:
    return SQLAlchemyProgressRepository(db)


def get_habit_service(db: Session) -> HabitService:
    habit_repo = get_habit_repository(db)
    return HabitService(habit_repo)


def get_progress_service(db: Session) -> ProgressService:
    progress_repo = get_progress_repository(db)
    habit_repo = get_habit_repository(db)
    strategies = get_strategies()
    return ProgressService(progress_repo, habit_repo, strategies)


def get_statistics_service(db: Session) -> StatisticsService:
    progress_repo = get_progress_repository(db)
    habit_repo = get_habit_repository(db)
    strategies = get_strategies()
    return StatisticsService(progress_repo, habit_repo, strategies)
