from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./monitoring.db"
    ALERT_ERROR_RATE_THRESHOLD: float = 0.05   # 5 %
    ALERT_LATENCY_MS_THRESHOLD: float = 500.0  # 500 ms

    class Config:
        env_file = ".env"


settings = Settings()
