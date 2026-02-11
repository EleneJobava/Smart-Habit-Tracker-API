from dataclasses import dataclass


@dataclass(frozen=True)
class HabitGoal:
    target_value: float
    unit: str

    def __post_init__(self) -> None:
        if self.target_value <= 0:
            raise ValueError(f"Target value must be positive: {self.target_value}")
        if not self.unit or not self.unit.strip():
            raise ValueError(f"Unit cannot be empty: {self.unit}")
