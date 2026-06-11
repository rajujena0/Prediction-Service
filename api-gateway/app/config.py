from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    USER_SERVICE_URL: str = "http://user-service:8001"
    PREDICTION_SERVICE_URL: str = "http://prediction-service:8002"
    TRAINING_SERVICE_URL: str = "http://training-service:8003"
    MODEL_REGISTRY_URL: str = "http://model-registry:8004"
    MONITORING_SERVICE_URL: str = "http://monitoring-service:8005"
    SECRET_KEY: str = "changeme"

    class Config:
        env_file = ".env"

settings = Settings()
