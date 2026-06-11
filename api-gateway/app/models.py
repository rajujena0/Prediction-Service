from pydantic import BaseModel
from typing import Any, Dict, List, Optional

class PredictionRequest(BaseModel):
    model_id: str = "default"
    features: List[Any]
    metadata: Optional[Dict[str, Any]] = {}

class TrainingRequest(BaseModel):
    model_name: str
    dataset_path: str
    hyperparameters: Optional[Dict[str, Any]] = {}
