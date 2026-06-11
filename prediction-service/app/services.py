import io
import pickle
import numpy as np
from typing import Any, Dict, List
from sklearn.ensemble import RandomForestClassifier
from sklearn.datasets import make_classification


class PredictionService:
    """
    Manages multiple loaded models in memory and runs inference.
    Swap `_build_default_model` for real model loading from the registry.
    """

    def __init__(self):
        self.models: Dict[str, Any] = {}

    async def load_default_model(self):
        """Build a simple demo model on startup so the service is immediately usable."""
        model = self._build_default_model()
        self.models["default"] = model

    def _build_default_model(self) -> RandomForestClassifier:
        X, y = make_classification(n_samples=200, n_features=4, random_state=42)
        clf = RandomForestClassifier(n_estimators=10, random_state=42)
        clf.fit(X, y)
        return clf

    async def load_model_from_bytes(self, model_id: str, data: bytes):
        model = pickle.loads(data)
        self.models[model_id] = model

    async def predict(self, model_id: str, features: List[Any]) -> Dict:
        if model_id not in self.models:
            raise ValueError(f"Model '{model_id}' not loaded. POST /models/{model_id}/load first.")
        model = self.models[model_id]
        X = np.array(features).reshape(1, -1)

        prediction = model.predict(X)[0]
        result = {"prediction": int(prediction)}

        if hasattr(model, "predict_proba"):
            proba = model.predict_proba(X)[0].tolist()
            result["probabilities"] = proba

        return result
