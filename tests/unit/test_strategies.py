from datetime import date, timedelta

from src.strategies.boolean_strategy import BooleanStrategy
from src.strategies.numeric_strategy import NumericStrategy


class TestBooleanStrategy:
    def test_validate_value_true(self) -> None:
        strategy = BooleanStrategy()
        assert strategy.validate_value(1.0)
        assert strategy.validate_value(0.0)

    def test_validate_value_false(self) -> None:
        strategy = BooleanStrategy()
        assert not strategy.validate_value(0.5)
        assert not strategy.validate_value(2.0)
        assert not strategy.validate_value(-1.0)

    def test_is_completed(self) -> None:
        strategy = BooleanStrategy()
        assert strategy.is_completed(1.0)
        assert not strategy.is_completed(0.0)

    def test_calculate_streak_empty(self) -> None:
        strategy = BooleanStrategy()
        assert strategy.calculate_streak([]) == 0

    def test_calculate_streak_single_day(self) -> None:
        strategy = BooleanStrategy()
        today = date.today()
        logs: list[tuple[date, float, float | None]] = [(today, 1.0, None)]
        assert strategy.calculate_streak(logs) == 1

    def test_calculate_streak_consecutive_days(self) -> None:
        strategy = BooleanStrategy()
        today = date.today()
        logs: list[tuple[date, float, float | None]] = [
            (today, 1.0, None),
            (today - timedelta(days=1), 1.0, None),
            (today - timedelta(days=2), 1.0, None),
        ]
        assert strategy.calculate_streak(logs) == 3

    def test_calculate_streak_broken_by_incomplete(self) -> None:
        strategy = BooleanStrategy()
        today = date.today()
        logs: list[tuple[date, float, float | None]] = [
            (today, 1.0, None),
            (today - timedelta(days=1), 0.0, None),
            (today - timedelta(days=2), 1.0, None),
        ]
        assert strategy.calculate_streak(logs) == 1

    def test_calculate_streak_broken_by_gap(self) -> None:
        strategy = BooleanStrategy()
        today = date.today()
        logs: list[tuple[date, float, float | None]] = [
            (today, 1.0, None),
            (today - timedelta(days=2), 1.0, None),
        ]
        assert strategy.calculate_streak(logs) == 1


class TestNumericStrategy:
    def test_validate_value_valid(self) -> None:
        strategy = NumericStrategy()
        assert strategy.validate_value(0.0)
        assert strategy.validate_value(10.5)
        assert strategy.validate_value(100)

    def test_validate_value_invalid(self) -> None:
        strategy = NumericStrategy()
        assert not strategy.validate_value(-5.0)
        assert not strategy.validate_value(True)
        assert not strategy.validate_value(False)

    def test_is_completed_without_target(self) -> None:
        strategy = NumericStrategy()
        assert strategy.is_completed(1.0)
        assert strategy.is_completed(0.1)
        assert not strategy.is_completed(0.0)

    def test_is_completed_with_target(self) -> None:
        strategy = NumericStrategy()
        assert strategy.is_completed(20.0, 20.0)
        assert strategy.is_completed(25.0, 20.0)
        assert not strategy.is_completed(15.0, 20.0)

    def test_calculate_streak_empty(self) -> None:
        strategy = NumericStrategy()
        assert strategy.calculate_streak([]) == 0

    def test_calculate_streak_with_target(self) -> None:
        strategy = NumericStrategy()
        today = date.today()
        logs: list[tuple[date, float, float | None]] = [
            (today, 25.0, 20.0),
            (today - timedelta(days=1), 20.0, 20.0),
            (today - timedelta(days=2), 30.0, 20.0),
        ]
        assert strategy.calculate_streak(logs) == 3

    def test_calculate_streak_broken_by_low_value(self) -> None:
        strategy = NumericStrategy()
        today = date.today()
        logs: list[tuple[date, float, float | None]] = [
            (today, 25.0, 20.0),
            (today - timedelta(days=1), 15.0, 20.0),
            (today - timedelta(days=2), 30.0, 20.0),
        ]
        assert strategy.calculate_streak(logs) == 1

    def test_calculate_streak_without_target(self) -> None:
        strategy = NumericStrategy()
        today = date.today()
        logs: list[tuple[date, float, float | None]] = [
            (today, 5.0, None),
            (today - timedelta(days=1), 10.0, None),
            (today - timedelta(days=2), 1.0, None),
        ]
        assert strategy.calculate_streak(logs) == 3

    def test_calculate_streak_broken_by_zero(self) -> None:
        strategy = NumericStrategy()
        today = date.today()
        logs: list[tuple[date, float, float | None]] = [
            (today, 5.0, None),
            (today - timedelta(days=1), 0.0, None),
            (today - timedelta(days=2), 10.0, None),
        ]
        assert strategy.calculate_streak(logs) == 1
