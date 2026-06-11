from pydantic import BaseModel
from typing import Any, Dict, Optional
from datetime import datetime

class TrainingRequest(BaseModel):
    model_name: str
    dataset_path: str
    algorithm: str = "random_forest"
    hyperparameters: Optional[Dict[str, Any]] = {}
    description: Optional[str] = None

class TrainingJob(BaseModel):
    job_id: str
    model_name: str
    status: str          # pending | running | completed | failed | cancelled
    algorithm: str
    hyperparameters: Dict[str, Any]
    dataset_path: str
    created_at: str
    completed_at: Optional[str] = None
    metrics: Optional[Dict[str, float]] = None
    error: Optional[str] = None
    registered_model_id: Optional[str] = None
