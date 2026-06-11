from pydantic import BaseModel
from typing import Any, Dict, Optional

class ModelCreate(BaseModel):
    name: str
    algorithm: str
    metrics: Optional[Dict[str, float]] = {}
    size_bytes: Optional[int] = 0
    description: Optional[str] = None
    tags: Optional[Dict[str, str]] = {}

class ModelRecord(BaseModel):
    id: str
    name: str
    version: int
    algorithm: str
    stage: str          # staging | production | archived
    metrics: Dict[str, float]
    size_bytes: int
    description: Optional[str] = None
    tags: Dict[str, str]
    created_at: str
