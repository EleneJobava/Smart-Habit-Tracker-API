from enum import Enum


class HabitType(Enum):
    BOOLEAN = "boolean"
    NUMERIC = "numeric"


class HabitCategory(str, Enum):
    HEALTH = "Health"
    LEARNING = "Learning"
    PRODUCTIVITY = "Productivity"
    LIFESTYLE = "Lifestyle"
    FITNESS = "Fitness"
