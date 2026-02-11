from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.application.dto import CreateHabitDTO, HabitGoalDTO, UpdateHabitDTO
from src.interfaces.api.dependencies import get_database, get_habit_service
from src.interfaces.schemas import (
    CreateHabitRequest,
    HabitGoalSchema,
    HabitResponse,
    MessageResponse,
    UpdateHabitRequest,
)

router = APIRouter(prefix="/habits", tags=["habits"])


def convert_to_create_dto(request: CreateHabitRequest) -> CreateHabitDTO:
    goal_dto = None
    if request.goal:
        goal_dto = HabitGoalDTO(
            target_value=request.goal.target_value, unit=request.goal.unit
        )

    return CreateHabitDTO(
        name=request.name,
        description=request.description,
        category=request.category,
        habit_type=request.habit_type,
        user_id=request.user_id,
        goal=goal_dto,
        parent_id=request.parent_id,
    )


def convert_to_update_dto(request: UpdateHabitRequest) -> UpdateHabitDTO:
    goal_dto = None
    if request.goal:
        goal_dto = HabitGoalDTO(
            target_value=request.goal.target_value, unit=request.goal.unit
        )

    return UpdateHabitDTO(
        name=request.name,
        description=request.description,
        category=request.category,
        goal=goal_dto,
    )


def dto_to_response(dto: Any) -> HabitResponse:
    goal_schema = None
    if dto.goal:
        goal_schema = HabitGoalSchema(
            target_value=dto.goal.target_value,
            unit=dto.goal.unit,
        )

    return HabitResponse(
        id=dto.id,
        name=dto.name,
        description=dto.description,
        category=dto.category,
        habit_type=dto.habit_type,
        user_id=dto.user_id,
        created_at=dto.created_at,
        goal=goal_schema,
        parent_id=dto.parent_id,
        children=[dto_to_response(child) for child in dto.children],
    )


@router.post(
    "",
    response_model=HabitResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new habit",
)
def create_habit(
        request: CreateHabitRequest,
        db: Annotated[Session, Depends(get_database)],
) -> HabitResponse:

    try:
        service = get_habit_service(db)
        dto = convert_to_create_dto(request)
        result = service.create_habit(dto)
        return dto_to_response(result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)
        ) from e


@router.get(
    "",
    response_model=list[HabitResponse],
    summary="List all habits for a user",
)
def list_habits(
        user_id: int,
        db: Annotated[Session, Depends(get_database)],
        root_only: bool = False,
) -> list[HabitResponse]:

    service = get_habit_service(db)

    if root_only:
        habits = service.get_root_habits(user_id)
    else:
        habits = service.get_all_habits(user_id)

    return [dto_to_response(habit) for habit in habits]


@router.get(
    "/{habit_id}",
    response_model=HabitResponse,
    summary="Get a specific habit",
)
def get_habit(
        habit_id: UUID,
        db: Annotated[Session, Depends(get_database)],
        include_children: bool = False,
) -> HabitResponse:

    service = get_habit_service(db)

    if include_children:
        habit = service.get_habit_with_children(habit_id)
    else:
        habit = service.get_habit(habit_id)

    if not habit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Habit with id {habit_id} not found",
        )

    return dto_to_response(habit)


@router.put(
    "/{habit_id}",
    response_model=HabitResponse,
    summary="Update a habit",
)
def update_habit(
        habit_id: UUID,
        request: UpdateHabitRequest,
        db: Annotated[Session, Depends(get_database)],
) -> HabitResponse:

    try:
        service = get_habit_service(db)
        dto = convert_to_update_dto(request)
        result = service.update_habit(habit_id, dto)
        return dto_to_response(result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)
        ) from e


@router.delete(
    "/{habit_id}",
    response_model=MessageResponse,
    summary="Delete a habit",
)
def delete_habit(
        habit_id: UUID,
        db: Annotated[Session, Depends(get_database)],
) -> MessageResponse:

    service = get_habit_service(db)
    success = service.delete_habit(habit_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Habit with id {habit_id} not found",
        )

    return MessageResponse(message=f"Habit {habit_id} deleted successfully")


@router.post(
    "/{parent_id}/subhabits",
    response_model=HabitResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a sub-habit to a parent habit",
)
def add_subhabit(
        parent_id: UUID,
        request: CreateHabitRequest,
        db: Annotated[Session, Depends(get_database)],
) -> HabitResponse:
    try:
        service = get_habit_service(db)
        dto = convert_to_create_dto(request)
        result = service.add_subhabit(parent_id, dto)
        return dto_to_response(result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)
        ) from e
