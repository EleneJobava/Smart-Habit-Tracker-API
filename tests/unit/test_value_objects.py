import pytest

from src.domain.value_objects import HabitGoal


class TestHabitGoal:
    def test_create_valid_goal(self) -> None:
        goal = HabitGoal(target_value=30.0, unit="minutes")
        assert goal.target_value == 30.0
        assert goal.unit == "minutes"

    def test_negative_target_value_raises_error(self) -> None:
        with pytest.raises(ValueError, match="Target value must be positive"):
            HabitGoal(target_value=-10.0, unit="minutes")

    def test_empty_unit_raises_error(self) -> None:
        with pytest.raises(ValueError, match="Unit cannot be empty"):
            HabitGoal(target_value=30.0, unit="")

    def test_whitespace_unit_raises_error(self) -> None:
        with pytest.raises(ValueError, match="Unit cannot be empty"):
            HabitGoal(target_value=30.0, unit="   ")

    def test_zero_target_value_raises_error(self) -> None:
        with pytest.raises(ValueError, match="Target value must be positive"):
            HabitGoal(target_value=0.0, unit="minutes")
