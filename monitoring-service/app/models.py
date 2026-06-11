from pydantic import BaseModel
from typing import Any, Dict, List, Optional


class LogEvent(BaseModel):
    event: str                          # e.g. "prediction", "training", "error"
    model_id: Optional[str] = None
    latency_ms: Optional[float] = None
    input_size: Optional[int] = None
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = {}


class MetricsSummary(BaseModel):
    total_predictions: int
    avg_latency_ms: Optional[float]
    p95_latency_ms: Optional[float]
    p99_latency_ms: Optional[float]
    error_count: int
    error_rate: float
    models_tracked: List[str]


class Alert(BaseModel):
    level: str          # info | warning | critical
    message: str
    model_id: Optional[str] = None
    metric: Optional[str] = None
    value: Optional[float] = None
    threshold: Optional[float] = None
