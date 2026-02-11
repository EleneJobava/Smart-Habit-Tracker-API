from datetime import date
from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from src.application.dto import CreateHabitLogDTO
from src.interfaces.api.dependencies import get_database, get_progress_service
from src.interfaces.schemas import CreateLogRequest, LogResponse, MessageResponse

router = APIRouter(prefix="/habits", tags=["progress"])


def convert_to_log_dto(request: CreateLogRequest) -> CreateHabitLogDTO:
    return CreateHabitLogDTO(
        habit_id=request.habit_id,
        date=request.date,
        value=request.value,
        notes=request.notes,
    )


def dto_to_response(dto: Any) -> LogResponse:
    return LogResponse(
        id=dto.id,
        habit_id=dto.habit_id,
        date=dto.date,
        value=dto.value,
        created_at=dto.created_at,
        notes=dto.notes,
    )


@router.post(
    "/{habit_id}/logs",
    response_model=LogResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Record progress for a habit",
)
def log_progress(
        habit_id: UUID,
        request: CreateLogRequest,
        db: Annotated[Session, Depends(get_database)],
) -> LogResponse:

    if request.habit_id != habit_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Habit ID in path must match habit ID in request body",
        )

    try:
        service = get_progress_service(db)
        dto = convert_to_log_dto(request)
        result = service.log_progress(dto)
        return dto_to_response(result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)
        ) from e


@router.get(
    "/{habit_id}/logs",
    response_model=list[LogResponse],
    summary="Get all logs for a habit",
)
def get_habit_logs(
        habit_id: UUID,
        db: Annotated[Session, Depends(get_database)],
        start_date: Annotated[
            date | None, Query(description="Start date filter")
        ] = None,
        end_date: Annotated[
            date | None, Query(description="End date filter")
        ] = None,
) -> list[LogResponse]:

    service = get_progress_service(db)

    if start_date and end_date:
        logs = service.get_logs_by_date_range(habit_id, start_date, end_date)
    else:
        logs = service.get_logs_by_habit(habit_id)

    return [dto_to_response(log) for log in logs]


@router.get(
    "/{habit_id}/logs/{log_date}",
    response_model=LogResponse,
    summary="Get log for a specific date",
)
def get_log_by_date(
        habit_id: UUID,
        log_date: date,
        db: Annotated[Session, Depends(get_database)],
) -> LogResponse:

    service = get_progress_service(db)
    log = service.get_log_by_date(habit_id, log_date)

    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No log found for habit {habit_id} on {log_date}",
        )

    return dto_to_response(log)


@router.delete(
    "/logs/{log_id}",
    response_model=MessageResponse,
    summary="Delete a progress log",
)
def delete_log(
        log_id: UUID,
        db: Annotated[Session, Depends(get_database)],
) -> MessageResponse:

    service = get_progress_service(db)
    success = service.delete_log(log_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Log with id {log_id} not found",
        )

    return MessageResponse(message=f"Log {log_id} deleted successfully")
