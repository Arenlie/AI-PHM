from datetime import datetime, timedelta
from jose import jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from .config import settings
from .database import get_db
from .models import User, UserPermission

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2 = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def create_token(data: dict):
    payload = data.copy(); payload["exp"] = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")


def verify_token(token: str):
    return jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])


def get_current_user(token: str = Depends(oauth2), db: Session = Depends(get_db)):
    try:
        sub = verify_token(token).get("sub")
    except Exception:
        raise HTTPException(401, "token invalid")
    user = db.query(User).filter_by(username=sub).first()
    if not user:
        raise HTTPException(401, "user not found")
    return user


def get_user_permissions(db: Session, user: User):
    if user.role == "admin":
        return {"*"}
    perms = {p.permission for p in db.query(UserPermission).filter_by(user_id=user.id).all()}
    return perms
