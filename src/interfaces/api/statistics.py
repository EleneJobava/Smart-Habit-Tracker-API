from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.interfaces.api.dependencies import get_database, get_statistics_service
from src.interfaces.schemas import StatisticsResponse

router = APIRouter(prefix="/habits", tags=["statistics"])


def dto_to_response(dto: Any) -> StatisticsResponse:
    return StatisticsResponse(
        habit_id=dto.habit_id,
        total_logs=dto.total_logs,
        current_streak=dto.current_streak,
        longest_streak=dto.longest_streak,
        average_value=dto.average_value,
        completion_rate=dto.completion_rate,
        last_logged=dto.last_logged,
    )


@router.get(
    "/{habit_id}/stats",
    response_model=StatisticsResponse,
    summary="Get statistics for a habit",
)
def get_habit_statistics(
        habit_id: UUID,
        db: Annotated[Session, Depends(get_database)],
) -> StatisticsResponse:

    service = get_statistics_service(db)
    stats = service.get_statistics(habit_id)

    if not stats:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Habit with id {habit_id} not found",
        )

    return dto_to_response(stats)
