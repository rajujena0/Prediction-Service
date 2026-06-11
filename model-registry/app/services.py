import uuid
from datetime import datetime
from app.models import ModelCreate, ModelRecord


class ModelRegistryService:
    def __init__(self):
        self.models: dict[str, ModelRecord] = {}

    def register(self, payload: ModelCreate) -> ModelRecord:
        # Auto-increment version per model name
        existing_versions = [
            m.version for m in self.models.values() if m.name == payload.name
        ]
        version = max(existing_versions, default=0) + 1

        record = ModelRecord(
            id=str(uuid.uuid4()),
            name=payload.name,
            version=version,
            algorithm=payload.algorithm,
            stage="staging",
            metrics=payload.metrics or {},
            size_bytes=payload.size_bytes or 0,
            description=payload.description,
            tags=payload.tags or {},
            created_at=datetime.utcnow().isoformat(),
        )
        self.models[record.id] = record
        return record
