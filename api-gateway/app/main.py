from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
import httpx
from app.config import settings
from app.models import PredictionRequest, TrainingRequest
from app.services import verify_token

app = FastAPI(title="AI Platform — API Gateway", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "api-gateway"}


# ── Auth (proxied to user-service) ────────────────────────────────────────────

@app.post("/auth/register")
async def register(request: Request):
    body = await request.json()
    async with httpx.AsyncClient() as client:
        resp = await client.post(f"{settings.USER_SERVICE_URL}/register", json=body)
    return resp.json()


@app.post("/auth/login")
async def login(request: Request):
    body = await request.json()
    async with httpx.AsyncClient() as client:
        resp = await client.post(f"{settings.USER_SERVICE_URL}/login", json=body)
    return resp.json()


# ── Predictions ───────────────────────────────────────────────────────────────

@app.post("/predict")
async def predict(payload: PredictionRequest, user=Depends(verify_token)):
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{settings.PREDICTION_SERVICE_URL}/predict",
            json=payload.dict(),
        )
    if resp.status_code != 200:
        raise HTTPException(status_code=resp.status_code, detail=resp.text)
    return resp.json()


# ── Training ──────────────────────────────────────────────────────────────────

@app.post("/train")
async def train(payload: TrainingRequest, user=Depends(verify_token)):
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{settings.TRAINING_SERVICE_URL}/train",
            json=payload.dict(),
        )
    if resp.status_code != 200:
        raise HTTPException(status_code=resp.status_code, detail=resp.text)
    return resp.json()


# ── Model Registry ────────────────────────────────────────────────────────────

@app.get("/models")
async def list_models(user=Depends(verify_token)):
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{settings.MODEL_REGISTRY_URL}/models")
    return resp.json()


@app.get("/models/{model_id}")
async def get_model(model_id: str, user=Depends(verify_token)):
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{settings.MODEL_REGISTRY_URL}/models/{model_id}")
    return resp.json()


# ── Monitoring ────────────────────────────────────────────────────────────────

@app.get("/metrics")
async def get_metrics(user=Depends(verify_token)):
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{settings.MONITORING_SERVICE_URL}/metrics")
    return resp.json()
