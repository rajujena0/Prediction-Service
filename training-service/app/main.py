from fastapi import FastAPI, HTTPException, BackgroundTasks
from app.models import TrainingRequest, TrainingJob
from app.services import TrainingService
from app.config import settings

app = FastAPI(title="Training Service", version="1.0.0")
training_service = TrainingService()


@app.get("/health")
async def health():
    return {"status": "ok", "service": "training-service"}


@app.post("/train", response_model=TrainingJob)
async def start_training(request: TrainingRequest, background_tasks: BackgroundTasks):
    job = training_service.create_job(request)
    background_tasks.add_task(training_service.run_training, job.job_id)
    return job


@app.get("/jobs", response_model=list[TrainingJob])
async def list_jobs():
    return list(training_service.jobs.values())


@app.get("/jobs/{job_id}", response_model=TrainingJob)
async def get_job(job_id: str):
    job = training_service.jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.delete("/jobs/{job_id}")
async def cancel_job(job_id: str):
    job = training_service.jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    training_service.jobs[job_id].status = "cancelled"
    return {"message": f"Job {job_id} cancelled"}
