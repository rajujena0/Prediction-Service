from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MODEL_REGISTRY_URL: str = "http://model-registry:8004"
    MONITORING_SERVICE_URL: str = "http://monitoring-service:8005"
    MODEL_PATH: str = "/app/models"

    class Config:
        env_file = ".env"

settings = Settings()
