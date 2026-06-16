from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://app:app@localhost:5432/bandwidth"
    session_secret: str = "change-me"
    cookie_name: str = "bw_session"
    frontend_url: str = "http://localhost:5173"
    default_capacity_hours: float = 40.0
    tz: str = "Asia/Hong_Kong"

    class Config:
        env_file = ".env"


settings = Settings()
