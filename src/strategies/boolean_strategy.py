from .habit_type_strategy import HabitTypeStrategy


class BooleanStrategy(HabitTypeStrategy):

    def validate_value(self, value: float) -> bool:
        return value in [0.0, 1.0]

    def is_completed(
        self, value: float, _target: float | None = None
    ) -> bool:
        return value == 1.0
