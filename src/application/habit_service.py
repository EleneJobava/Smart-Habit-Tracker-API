from uuid import UUID, uuid4

from src.application.dto import (
    CreateHabitDTO,
    HabitDTO,
    HabitGoalDTO,
    UpdateHabitDTO,
)
from src.domain.entities import Habit
from src.domain.repositories.habit_repository import HabitRepository
from src.domain.value_objects import HabitGoal


class HabitService:
    def __init__(self, habit_repository: HabitRepository) -> None:
        self.habit_repository = habit_repository

    def create_habit(self, dto: CreateHabitDTO) -> HabitDTO:
        if dto.parent_id:
            parent = self.habit_repository.get_by_id(dto.parent_id)
            if not parent:
                raise ValueError(f"Parent habit with id {dto.parent_id} not found")
            if parent.user_id != dto.user_id:
                raise ValueError("Cannot add habit to parent from different user")

        goal = None
        if dto.goal:
            goal = HabitGoal(
                target_value=dto.goal.target_value,
                unit=dto.goal.unit
            )

        habit = Habit(
            id=uuid4(),
            name=dto.name,
            description=dto.description,
            category=dto.category,
            habit_type=dto.habit_type,
            user_id=dto.user_id,
            goal=goal,
            parent_id=dto.parent_id,
        )

        saved_habit = self.habit_repository.add(habit)
        return self._entity_to_dto(saved_habit)

    def get_habit(self, habit_id: UUID) -> HabitDTO | None:
        habit = self.habit_repository.get_by_id(habit_id)
        return self._entity_to_dto(habit) if habit else None

    def get_all_habits(self, user_id: int) -> list[HabitDTO]:
        habits = self.habit_repository.get_by_user_id(user_id)
        return [self._entity_to_dto(habit) for habit in habits]

    def get_root_habits(self, user_id: int) -> list[HabitDTO]:
        habits = self.habit_repository.get_root_habits_by_user(user_id)
        return [self._entity_to_dto(habit) for habit in habits]

    def get_habit_with_children(self, habit_id: UUID) -> HabitDTO | None:
        habit = self.habit_repository.get_habit_with_children(habit_id)
        if not habit:
            return None

        dto = self._entity_to_dto(habit)
        dto.children = [self._entity_to_dto(child) for child in habit.children]
        return dto

    def update_habit(self, habit_id: UUID, dto: UpdateHabitDTO) -> HabitDTO:
        habit = self.habit_repository.get_by_id(habit_id)
        if not habit:
            raise ValueError(f"Habit with id {habit_id} not found")

        if dto.name is not None:
            habit.name = dto.name
        if dto.description is not None:
            habit.description = dto.description
        if dto.category is not None:
            habit.category = dto.category
        if dto.goal is not None:
            habit.goal = HabitGoal(
                target_value=dto.goal.target_value,
                unit=dto.goal.unit
            )

        updated_habit = self.habit_repository.update(habit)
        return self._entity_to_dto(updated_habit)

    def delete_habit(self, habit_id: UUID) -> bool:
        return self.habit_repository.delete(habit_id)

    def add_subhabit(self, parent_id: UUID, child_dto: CreateHabitDTO) -> HabitDTO:
        parent = self.habit_repository.get_by_id(parent_id)
        if not parent:
            raise ValueError(f"Parent habit with id {parent_id} not found")

        if parent.user_id != child_dto.user_id:
            raise ValueError("Cannot add habit to parent from different user")

        child_dto.parent_id = parent_id
        return self.create_habit(child_dto)

    def _entity_to_dto(self, habit: Habit) -> HabitDTO:
        goal_dto = None
        if habit.goal:
            goal_dto = HabitGoalDTO(
                target_value=habit.goal.target_value,
                unit=habit.goal.unit
            )

        return HabitDTO(
            id=habit.id,
            name=habit.name,
            description=habit.description,
            category=habit.category,
            habit_type=habit.habit_type,
            user_id=habit.user_id,
            goal=goal_dto,
            parent_id=habit.parent_id,
            created_at=habit.created_at,
            children=[],
        )
