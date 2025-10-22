# app/routers/auth.py

from fastapi import APIRouter
from datetime import datetime, timedelta
from jose import jwt

from app.config import settings

# Tạo router cho người dùng
router = APIRouter(prefix="/auth", tags=["auth"])

SECRET_KEY = settings.SECRET_KEY
ALGORITHM = "HS256"


@router.post("/login-token")
def login_token():
    # ✅ login thành công (fake user)
    data = {"sub": "user123", "role": "user", "exp": datetime.utcnow() + timedelta(hours=1)}
    token = jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)
    return {"access_token": token, "token_type": "bearer"}


@router.get("/guest-token")
def guest_token():
    data = {"sub": "guest", "role": "guest", "exp": datetime.utcnow() + timedelta(minutes=30)}
    token = jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)
    return {"access_token": token, "token_type": "bearer"}
