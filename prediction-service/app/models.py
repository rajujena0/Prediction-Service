from pydantic import BaseModel
from typing import Any, Dict, List, Optional

class PredictionRequest(BaseModel):
    model_id: str = "default"
    features: List[Any]
    metadata: Optional[Dict[str, Any]] = {}

class PredictionResponse(BaseModel):
    model_id: str
    prediction: Any
    probabilities: Optional[List[float]] = None
    latency_ms: float
