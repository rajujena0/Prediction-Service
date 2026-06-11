from fastapi import FastAPI, HTTPException
from app.models import ModelCreate, ModelRecord
from app.services import ModelRegistryService

app = FastAPI(title="Model Registry", version="1.0.0")
registry = ModelRegistryService()


@app.get("/health")
async def health():
    return {"status": "ok", "service": "model-registry",
            "total_models": len(registry.models)}


@app.post("/models", response_model=ModelRecord)
async def register_model(payload: ModelCreate):
    return registry.register(payload)


@app.get("/models", response_model=list[ModelRecord])
async def list_models(name: str = None, algorithm: str = None):
    results = list(registry.models.values())
    if name:
        results = [m for m in results if m.name == name]
    if algorithm:
        results = [m for m in results if m.algorithm == algorithm]
    return results


@app.get("/models/{model_id}", response_model=ModelRecord)
async def get_model(model_id: str):
    model = registry.models.get(model_id)
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    return model


@app.put("/models/{model_id}/promote")
async def promote_model(model_id: str, stage: str = "production"):
    model = registry.models.get(model_id)
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    registry.models[model_id].stage = stage
    return {"message": f"Model {model_id} promoted to {stage}"}


@app.delete("/models/{model_id}")
async def delete_model(model_id: str):
    if model_id not in registry.models:
        raise HTTPException(status_code=404, detail="Model not found")
    del registry.models[model_id]
    return {"message": f"Model {model_id} deleted"}


@app.get("/models/{model_id}/versions", response_model=list[ModelRecord])
async def get_model_versions(model_id: str):
    model = registry.models.get(model_id)
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    return [m for m in registry.models.values() if m.name == model.name]
