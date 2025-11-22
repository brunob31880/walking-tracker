from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Walking Tracker API"
    environment: str = "development"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/walking_tracker"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
