# AI Platform — Microservices Architecture

A production-ready AI/ML microservices platform built with Python (FastAPI).

## Services

| Service | Port | Description |
|---|---|---|
| api-gateway | 8000 | Single entry point, routing & auth |
| user-service | 8001 | User management & JWT auth |
| prediction-service | 8002 | Run ML model inference |
| training-service | 8003 | Trigger & manage model training jobs |
| model-registry | 8004 | Store, version & retrieve models |
| monitoring-service | 8005 | Metrics, drift detection & alerts |

## Quick Start

```bash
# Start all services
docker-compose up --build

# Run a prediction
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"features": [1.2, 3.4, 5.6]}'
```

## Project Structure

```
ai-platform/
├── docker-compose.yml          # Orchestrate all services locally
├── k8s/                        # Cluster-wide K8s manifests
├── api-gateway/
├── user-service/
├── prediction-service/
├── training-service/
├── model-registry/
└── monitoring-service/
```

Each service follows this layout:
```
<service>/
├── app/
│   ├── __init__.py
│   ├── main.py         # FastAPI app & routes
│   ├── models.py       # Pydantic schemas
│   ├── services.py     # Business logic
│   └── config.py       # Settings via env vars
├── tests/
│   ├── __init__.py
│   └── test_main.py
├── Dockerfile
├── requirements.txt
├── Jenkinsfile
└── k8s/
    ├── deployment.yaml
    └── service.yaml
```

## CI/CD

Each service has its own `Jenkinsfile` with stages:
1. **Lint** — flake8
2. **Test** — pytest with coverage
3. **Build** — Docker image
4. **Push** — Push to container registry
5. **Deploy** — Apply K8s manifests

## Environment Variables

Copy `.env.example` to `.env` and fill in values before running locally.
