from abc import ABC, abstractmethod
from datetime import date, timedelta


class HabitTypeStrategy(ABC):

    @abstractmethod
    def validate_value(self, value: float) -> bool:
        pass

    @abstractmethod
    def is_completed(self, value: float, target: float | None = None) -> bool:
        pass

    def calculate_streak(
            self,
            logs: list[tuple[date, float, float | None]]
    ) -> int:
        if not logs:
            return 0

        sorted_logs = sorted(logs, key=lambda x: x[0], reverse=True)
        most_recent_date = sorted_logs[0][0]
        today = date.today()

        days_since_last_log = (today - most_recent_date).days

        if days_since_last_log > 1:
            return 0

        streak = 0
        expected_date = most_recent_date

        for log_date, value, target in sorted_logs:
            if log_date > expected_date:
                continue

            if log_date < expected_date:
                break

            if not self.is_completed(value, target):
                break

            streak += 1
            expected_date = log_date - timedelta(days=1)

        return streak

    def calculate_longest_streak(
            self,
            logs: list[tuple[date, float, float | None]]
    ) -> int:
        if not logs:
            return 0

        sorted_logs = sorted(logs, key=lambda x: x[0])

        longest_streak = 0
        current_streak = 0
        prev_date: date | None = None

        for log_date, value, target in sorted_logs:
            is_complete = self.is_completed(value, target)

            if prev_date is None:
                current_streak = 1 if is_complete else 0
            else:
                days_diff = (log_date - prev_date).days

                if days_diff == 1 and is_complete:
                    current_streak += 1
                elif is_complete:
                    current_streak = 1
                else:
                    current_streak = 0

            longest_streak = max(longest_streak, current_streak)
            prev_date = log_date

        return longest_streak
