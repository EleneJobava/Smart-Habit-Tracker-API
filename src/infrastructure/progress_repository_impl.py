from datetime import date, datetime, time
from uuid import UUID

from sqlalchemy import and_
from sqlalchemy.orm import Session

from src.domain.entities import HabitLog
from src.domain.repositories.progress_repository import ProgressRepository

from .models import HabitLogModel


class SQLAlchemyProgressRepository(ProgressRepository):

    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, entity: HabitLog) -> HabitLog:
        model = self._entity_to_model(entity)
        self.session.add(model)
        self.session.commit()
        self.session.refresh(model)
        return self._model_to_entity(model)

    def get_by_id(self, entity_id: UUID) -> HabitLog | None:
        model = (
            self.session.query(HabitLogModel)
            .filter(HabitLogModel.id == entity_id)
            .first()
        )
        return self._model_to_entity(model) if model else None

    def get_all(self) -> list[HabitLog]:
        models = self.session.query(HabitLogModel).all()
        return [self._model_to_entity(model) for model in models]

    def update(self, entity: HabitLog) -> HabitLog:
        model = (
            self.session.query(HabitLogModel)
            .filter(HabitLogModel.id == entity.id)
            .first()
        )
        if not model:
            raise ValueError(f"HabitLog with id {entity.id} not found")

        model.value = entity.value
        model.notes = entity.notes
        model.date = entity.date

        self.session.commit()
        self.session.refresh(model)
        return self._model_to_entity(model)

    def delete(self, entity_id: UUID) -> bool:
        model = (
            self.session.query(HabitLogModel)
            .filter(HabitLogModel.id == entity_id)
            .first()
        )
        if not model:
            return False
        self.session.delete(model)
        self.session.commit()
        return True

    def exists(self, entity_id: UUID) -> bool:
        return bool(
            self.session.query(HabitLogModel)
            .filter(HabitLogModel.id == entity_id)
            .count()
            > 0
        )

    def get_by_habit_id(self, habit_id: UUID) -> list[HabitLog]:
        models = (
            self.session.query(HabitLogModel)
            .filter(HabitLogModel.habit_id == habit_id)
            .order_by(HabitLogModel.date.desc())
            .all()
        )
        return [self._model_to_entity(model) for model in models]

    def get_by_habit_and_date_range(
            self,
            habit_id: UUID,
            start_date: date,
            end_date: date
    ) -> list[HabitLog]:
        start_datetime = datetime.combine(start_date, time.min)
        end_datetime = datetime.combine(end_date, time.max)

        models = (
            self.session.query(HabitLogModel)
            .filter(
                and_(
                    HabitLogModel.habit_id == habit_id,
                    HabitLogModel.date >= start_datetime,
                    HabitLogModel.date <= end_datetime
                )
            )
            .order_by(HabitLogModel.date.desc())
            .all()
        )
        return [self._model_to_entity(model) for model in models]

    def get_by_habit_and_date(
            self,
            habit_id: UUID,
            log_date: date
    ) -> HabitLog | None:
        start_datetime = datetime.combine(log_date, time.min)
        end_datetime = datetime.combine(log_date, time.max)

        model = (
            self.session.query(HabitLogModel)
            .filter(
                and_(
                    HabitLogModel.habit_id == habit_id,
                    HabitLogModel.date >= start_datetime,
                    HabitLogModel.date <= end_datetime
                )
            )
            .first()
        )
        return self._model_to_entity(model) if model else None

    def get_latest_log(self, habit_id: UUID) -> HabitLog | None:
        model = (
            self.session.query(HabitLogModel)
            .filter(HabitLogModel.habit_id == habit_id)
            .order_by(HabitLogModel.date.desc())
            .first()
        )
        return self._model_to_entity(model) if model else None

    def delete_by_habit_id(self, habit_id: UUID) -> int:
        result = (
            self.session.query(HabitLogModel)
            .filter(HabitLogModel.habit_id == habit_id)
            .delete()
        )
        self.session.commit()
        return int(result)

    def _entity_to_model(self, entity: HabitLog) -> HabitLogModel:
        log_date = entity.date
        if isinstance(log_date, date):
            log_date = datetime.combine(log_date, time.min)

        return HabitLogModel(
            id=entity.id,
            habit_id=entity.habit_id,
            date=log_date,
            value=entity.value,
            notes=entity.notes,
            created_at=entity.created_at,
        )

    def _model_to_entity(self, model: HabitLogModel) -> HabitLog:
        log_date_value: datetime
        if isinstance(model.date, datetime):
            log_date_value = model.date
        else:
            log_date_value = datetime.combine(model.date, time.min)

        return HabitLog(
            id=model.id,
            habit_id=model.habit_id,
            date=log_date_value,
            value=model.value,
            notes=model.notes,
            created_at=model.created_at,
        )
