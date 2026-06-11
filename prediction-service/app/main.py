from fastapi import FastAPI, HTTPException
from app.models import PredictionRequest, PredictionResponse
from app.services import PredictionService
from app.config import settings
import httpx
import time

app = FastAPI(title="Prediction Service", version="1.0.0")
prediction_service = PredictionService()


@app.on_event("startup")
async def startup():
    await prediction_service.load_default_model()


@app.get("/health")
async def health():
    return {"status": "ok", "service": "prediction-service",
            "loaded_models": list(prediction_service.models.keys())}


@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    start = time.time()
    try:
        result = await prediction_service.predict(request.model_id, request.features)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

    latency_ms = round((time.time() - start) * 1000, 2)

    # Fire-and-forget: log to monitoring service
    try:
        async with httpx.AsyncClient(timeout=1.0) as client:
            await client.post(f"{settings.MONITORING_SERVICE_URL}/log", json={
                "event": "prediction",
                "model_id": request.model_id,
                "latency_ms": latency_ms,
                "input_size": len(request.features),
            })
    except Exception:
        pass  # non-critical

    return PredictionResponse(
        model_id=request.model_id,
        prediction=result["prediction"],
        probabilities=result.get("probabilities"),
        latency_ms=latency_ms,
    )


@app.post("/models/{model_id}/load")
async def load_model(model_id: str):
    """Pull a model from the registry and load it into memory."""
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{settings.MODEL_REGISTRY_URL}/models/{model_id}/download")
            resp.raise_for_status()
        await prediction_service.load_model_from_bytes(model_id, resp.content)
        return {"message": f"Model {model_id} loaded successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
