from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./registry.db"
    STORAGE_PATH: str = "/app/storage"

    class Config:
        env_file = ".env"

settings = Settings()
