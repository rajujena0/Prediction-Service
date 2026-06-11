from fastapi import FastAPI, HTTPException, Depends
from app.models import UserCreate, UserLogin, Token
from app.services import create_user, authenticate_user, create_access_token
from app.config import settings

app = FastAPI(title="User Service", version="1.0.0")


@app.get("/health")
async def health():
    return {"status": "ok", "service": "user-service"}


@app.post("/register", response_model=dict)
async def register(user: UserCreate):
    existing = await get_user_by_email(user.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    new_user = await create_user(user)
    return {"id": new_user["id"], "email": new_user["email"], "message": "User created"}


@app.post("/login", response_model=Token)
async def login(credentials: UserLogin):
    user = await authenticate_user(credentials.email, credentials.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({"sub": user["id"], "email": user["email"]})
    return {"access_token": token, "token_type": "bearer"}


@app.get("/users/{user_id}")
async def get_user(user_id: str):
    from app.services import get_user_by_id
    user = await get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"id": user["id"], "email": user["email"]}


async def get_user_by_email(email: str):
    from app.services import find_user_by_email
    return await find_user_by_email(email)
