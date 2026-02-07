# app/auth/routers/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.auth import models, schemas
from app.database import get_db
from ..security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    RoleEnum,
    verify_role
)

router = APIRouter(prefix="/auth", tags=["Auth"])

# ---------- Utility pour dépendance rôle ----------
def require_role(role: RoleEnum):
    def wrapper(current_user=Depends(get_current_user)):
        verify_role(current_user.role, role)
        return current_user
    return Depends(wrapper)

# ---------- Endpoint pour créer un utilisateur ----------
@router.post("/register", response_model=schemas.TokenOut)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed = hash_password(user.password)
    db_user = models.User(email=user.email, hashed_password=hashed, role=user.role.value)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    access_token =_
