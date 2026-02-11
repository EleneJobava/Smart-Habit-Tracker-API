from .habit_type_strategy import HabitTypeStrategy


class NumericStrategy(HabitTypeStrategy):

    def validate_value(self, value: float) -> bool:
        return (
            isinstance(value, int | float)
            and not isinstance(value, bool)
            and value >= 0
        )

    def is_completed(self, value: float, target: float | None = None) -> bool:
        if target is None:
            return value > 0
        return value >= target
