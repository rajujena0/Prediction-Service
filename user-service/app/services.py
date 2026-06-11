import uuid
from datetime import datetime, timedelta
from passlib.context import CryptContext
from jose import jwt
from app.config import settings
from app.models import UserCreate

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# In-memory store; swap for a real DB (SQLAlchemy / asyncpg) in production
_users: dict = {}


async def create_user(user: UserCreate) -> dict:
    user_id = str(uuid.uuid4())
    hashed = pwd_context.hash(user.password)
    record = {
        "id": user_id,
        "email": user.email,
        "full_name": user.full_name,
        "hashed_password": hashed,
    }
    _users[user_id] = record
    return record


async def find_user_by_email(email: str):
    return next((u for u in _users.values() if u["email"] == email), None)


async def get_user_by_id(user_id: str):
    return _users.get(user_id)


async def authenticate_user(email: str, password: str):
    user = await find_user_by_email(email)
    if not user:
        return None
    if not pwd_context.verify(password, user["hashed_password"]):
        return None
    return user


def create_access_token(data: dict) -> str:
    payload = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload.update({"exp": expire})
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")
