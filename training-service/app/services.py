import uuid
import pickle
import io
import asyncio
import httpx
import numpy as np
from datetime import datetime
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score
from sklearn.datasets import make_classification

from app.models import TrainingRequest, TrainingJob
from app.config import settings

ALGORITHMS = {
    "random_forest": RandomForestClassifier,
    "gradient_boosting": GradientBoostingClassifier,
    "logistic_regression": LogisticRegression,
}


class TrainingService:
    def __init__(self):
        self.jobs: dict[str, TrainingJob] = {}

    def create_job(self, request: TrainingRequest) -> TrainingJob:
        job = TrainingJob(
            job_id=str(uuid.uuid4()),
            model_name=request.model_name,
            status="pending",
            algorithm=request.algorithm,
            hyperparameters=request.hyperparameters or {},
            dataset_path=request.dataset_path,
            created_at=datetime.utcnow().isoformat(),
        )
        self.jobs[job.job_id] = job
        return job

    async def run_training(self, job_id: str):
        job = self.jobs[job_id]
        job.status = "running"

        try:
            # Load or generate dataset
            X, y = self._load_dataset(job.dataset_path)
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )

            # Build and train model
            algo_cls = ALGORITHMS.get(job.algorithm, RandomForestClassifier)
            model = algo_cls(**job.hyperparameters)
            await asyncio.to_thread(model.fit, X_train, y_train)

            # Evaluate
            preds = model.predict(X_test)
            metrics = {
                "accuracy": round(accuracy_score(y_test, preds), 4),
                "f1_score": round(f1_score(y_test, preds, average="weighted"), 4),
                "train_samples": len(X_train),
                "test_samples": len(X_test),
            }

            # Register the model
            model_bytes = pickle.dumps(model)
            registered_id = await self._register_model(
                job.model_name, model_bytes, metrics, job.algorithm
            )

            job.status = "completed"
            job.metrics = metrics
            job.completed_at = datetime.utcnow().isoformat()
            job.registered_model_id = registered_id

        except Exception as e:
            job.status = "failed"
            job.error = str(e)
            job.completed_at = datetime.utcnow().isoformat()

    def _load_dataset(self, dataset_path: str):
        """
        In production: load from S3/GCS/local path.
        Here we generate synthetic data for demo purposes.
        """
        X, y = make_classification(
            n_samples=500, n_features=10, n_informative=5, random_state=42
        )
        return X, y

    async def _register_model(
        self, name: str, model_bytes: bytes, metrics: dict, algorithm: str
    ) -> str:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(
                    f"{settings.MODEL_REGISTRY_URL}/models",
                    json={
                        "name": name,
                        "algorithm": algorithm,
                        "metrics": metrics,
                        "size_bytes": len(model_bytes),
                    },
                )
                resp.raise_for_status()
                return resp.json().get("id", "unknown")
        except Exception:
            return "registration-failed"
