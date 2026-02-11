from datetime import date, datetime
from uuid import UUID

from src.application.dto import StatisticsDTO
from src.domain.entities import HabitLog
from src.domain.enums import HabitType
from src.domain.repositories.habit_repository import HabitRepository
from src.domain.repositories.progress_repository import ProgressRepository
from src.strategies.habit_type_strategy import HabitTypeStrategy


class StatisticsService:

    def __init__(
        self,
        progress_repository: ProgressRepository,
        habit_repository: HabitRepository,
        strategies: dict[HabitType, HabitTypeStrategy],
    ) -> None:
        self.progress_repository = progress_repository
        self.habit_repository = habit_repository
        self.strategies = strategies

    def get_statistics(self, habit_id: UUID) -> StatisticsDTO | None:
        habit = self.habit_repository.get_by_id(habit_id)
        if not habit:
            return None

        logs = self.progress_repository.get_by_habit_id(habit_id)

        if not logs:
            return self._create_empty_statistics(habit_id)

        strategy = self._get_strategy_for_habit(habit.habit_type)
        target = habit.goal.target_value if habit.goal else None

        log_data = self._prepare_log_data(logs, target)

        current_streak = strategy.calculate_streak(log_data)
        longest_streak = strategy.calculate_longest_streak(log_data)
        total_logs = len(logs)
        average_value = self._calculate_average(logs)
        completion_rate = self._calculate_completion_rate(logs, strategy, target)

        latest_log = self.progress_repository.get_latest_log(habit_id)
        last_logged = latest_log.date if latest_log else None

        return StatisticsDTO(
            habit_id=habit_id,
            total_logs=total_logs,
            current_streak=current_streak,
            longest_streak=longest_streak,
            average_value=round(average_value, 2),
            completion_rate=round(completion_rate, 2),
            last_logged=last_logged,
        )

    def _get_strategy_for_habit(self, habit_type: HabitType) -> HabitTypeStrategy:
        strategy = self.strategies.get(habit_type)
        if not strategy:
            raise ValueError(f"No strategy found for habit type {habit_type}")
        return strategy

    def _prepare_log_data(
        self,
        logs: list[HabitLog],
        target: float | None
    ) -> list[tuple[date, float, float | None]]:
        return [
            (
                log.date.date() if isinstance(log.date, datetime) else log.date,
                log.value,
                target
            )
            for log in logs
        ]

    def _calculate_average(self, logs: list[HabitLog]) -> float:
        if not logs:
            return 0.0
        total: float = sum(log.value for log in logs)
        return total / len(logs)

    def _calculate_completion_rate(
        self,
        logs: list[HabitLog],
        strategy: HabitTypeStrategy,
        target: float | None
    ) -> float:
        if not logs:
            return 0.0

        completed_count = sum(
            1 for log in logs if strategy.is_completed(log.value, target)
        )
        return (completed_count / len(logs)) * 100

    def _create_empty_statistics(self, habit_id: UUID) -> StatisticsDTO:
        return StatisticsDTO(
            habit_id=habit_id,
            total_logs=0,
            current_streak=0,
            longest_streak=0,
            average_value=0.0,
            completion_rate=0.0,
            last_logged=None,
        )
