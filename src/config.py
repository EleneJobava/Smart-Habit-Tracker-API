from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./habit_tracker.db"
    DEBUG: bool = False

    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "Smart Habit Tracker API"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
