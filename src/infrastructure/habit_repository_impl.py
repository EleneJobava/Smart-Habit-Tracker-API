from uuid import UUID

from sqlalchemy.orm import Session, joinedload

from src.domain.entities import Habit
from src.domain.repositories.habit_repository import HabitRepository
from src.domain.value_objects import HabitGoal

from .models import HabitModel


class SQLAlchemyHabitRepository(HabitRepository):

    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, entity: Habit) -> Habit:
        model = self._entity_to_model(entity)
        self.session.add(model)
        self.session.commit()
        self.session.refresh(model)
        return self._model_to_entity(model)

    def get_by_id(self, entity_id: UUID) -> Habit | None:
        model = (
            self.session.query(HabitModel)
            .filter(HabitModel.id == entity_id)
            .first()
        )
        return self._model_to_entity(model) if model else None

    def get_all(self) -> list[Habit]:
        models = self.session.query(HabitModel).all()
        return [self._model_to_entity(model) for model in models]

    def update(self, entity: Habit) -> Habit:
        model = (
            self.session.query(HabitModel)
            .filter(HabitModel.id == entity.id)
            .first()
        )
        if not model:
            raise ValueError(f"Habit with id {entity.id} not found")

        model.name = entity.name
        model.description = entity.description
        model.category = entity.category
        model.habit_type = entity.habit_type
        model.parent_id = entity.parent_id

        if entity.goal:
            model.goal_target_value = entity.goal.target_value
            model.goal_unit = entity.goal.unit
        else:
            model.goal_target_value = None
            model.goal_unit = None

        self.session.commit()
        self.session.refresh(model)
        return self._model_to_entity(model)

    def delete(self, entity_id: UUID) -> bool:
        model = (
            self.session.query(HabitModel)
            .filter(HabitModel.id == entity_id)
            .first()
        )
        if not model:
            return False
        self.session.delete(model)
        self.session.commit()
        return True

    def exists(self, entity_id: UUID) -> bool:
        return bool(
            self.session.query(HabitModel)
            .filter(HabitModel.id == entity_id)
            .count()
            > 0
        )

    def get_by_user_id(self, user_id: int) -> list[Habit]:
        models = (
            self.session.query(HabitModel)
            .filter(HabitModel.user_id == user_id)
            .all()
        )
        return [self._model_to_entity(model) for model in models]

    def get_root_habits_by_user(self, user_id: int) -> list[Habit]:
        models = (
            self.session.query(HabitModel)
            .filter(HabitModel.user_id == user_id, HabitModel.parent_id.is_(None))
            .all()
        )
        return [self._model_to_entity(model) for model in models]

    def get_subhabits(self, parent_id: UUID) -> list[Habit]:
        models = (
            self.session.query(HabitModel)
            .filter(HabitModel.parent_id == parent_id)
            .all()
        )
        return [self._model_to_entity(model) for model in models]

    def get_habit_with_children(self, habit_id: UUID) -> Habit | None:
        model = (
            self.session.query(HabitModel)
            .options(joinedload(HabitModel.children))
            .filter(HabitModel.id == habit_id)
            .first()
        )
        if not model:
            return None

        habit = self._model_to_entity(model)
        habit.children = [self._model_to_entity(child) for child in model.children]
        return habit

    def _entity_to_model(self, entity: Habit) -> HabitModel:
        model = HabitModel(
            id=entity.id,
            name=entity.name,
            description=entity.description,
            category=entity.category,
            habit_type=entity.habit_type,
            user_id=entity.user_id,
            parent_id=entity.parent_id,
            created_at=entity.created_at,
        )

        if entity.goal:
            model.goal_target_value = entity.goal.target_value
            model.goal_unit = entity.goal.unit

        return model

    def _model_to_entity(self, model: HabitModel) -> Habit:
        goal = None
        if model.goal_target_value is not None and model.goal_unit:
            goal = HabitGoal(
                target_value=model.goal_target_value, unit=model.goal_unit
            )

        return Habit(
            id=model.id,
            name=model.name,
            description=model.description,
            category=model.category,
            habit_type=model.habit_type,
            user_id=model.user_id,
            goal=goal,
            parent_id=model.parent_id,
            created_at=model.created_at,
            children=[],
        )
