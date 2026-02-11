from collections.abc import Generator
from datetime import datetime
from typing import Any
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from src.application.habit_service import HabitService
from src.application.progress_service import ProgressService
from src.application.statistics_service import StatisticsService
from src.domain.entities import Habit
from src.domain.enums import HabitCategory, HabitType
from src.domain.value_objects import HabitGoal
from src.infrastructure.habit_repository_impl import SQLAlchemyHabitRepository
from src.infrastructure.models import Base
from src.infrastructure.progress_repository_impl import SQLAlchemyProgressRepository
from src.interfaces.api.dependencies import (
    get_database,
    get_strategies,
)
from src.main import app


@pytest.fixture
def test_engine() -> Any:
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    return engine


@pytest.fixture
def test_db(test_engine: Any) -> Generator[Session]:
    testing_session_local = sessionmaker(
        autocommit=False, autoflush=False, bind=test_engine
    )
    db = testing_session_local()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def habit_repository(test_db: Session) -> SQLAlchemyHabitRepository:
    return SQLAlchemyHabitRepository(test_db)


@pytest.fixture
def progress_repository(test_db: Session) -> SQLAlchemyProgressRepository:
    return SQLAlchemyProgressRepository(test_db)


@pytest.fixture
def habit_service(habit_repository: SQLAlchemyHabitRepository) -> HabitService:
    return HabitService(habit_repository)


@pytest.fixture
def progress_service(
        progress_repository: SQLAlchemyProgressRepository,
        habit_repository: SQLAlchemyHabitRepository,
) -> ProgressService:
    strategies = get_strategies()
    return ProgressService(progress_repository, habit_repository, strategies)


@pytest.fixture
def statistics_service(
        progress_repository: SQLAlchemyProgressRepository,
        habit_repository: SQLAlchemyHabitRepository,
) -> StatisticsService:
    strategies = get_strategies()
    return StatisticsService(progress_repository, habit_repository, strategies)


@pytest.fixture
def sample_habit() -> Habit:
    return Habit(
        id=uuid4(),
        name="Morning Exercise",
        description="Exercise for 30 minutes",
        category=HabitCategory.HEALTH,
        habit_type=HabitType.BOOLEAN,
        user_id=1,
        goal=HabitGoal(target_value=1.0, unit="completion"),
        created_at=datetime.utcnow(),
    )


@pytest.fixture
def sample_numeric_habit() -> Habit:
    return Habit(
        id=uuid4(),
        name="Read Pages",
        description="Read at least 20 pages",
        category=HabitCategory.LEARNING,
        habit_type=HabitType.NUMERIC,
        user_id=1,
        goal=HabitGoal(target_value=20.0, unit="pages"),
        created_at=datetime.utcnow(),
    )


@pytest.fixture
def client(test_db: Session) -> Generator[TestClient]:
    def override_get_db() -> Generator[Session]:
        try:
            yield test_db
        finally:
            pass

    app.dependency_overrides[get_database] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
