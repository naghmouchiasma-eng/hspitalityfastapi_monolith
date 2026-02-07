# dependencies.py
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from .security import decode_token, verify_role, RoleEnum

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = decode_token(token)
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return payload

def require_role(role: RoleEnum):
    def role_checker(payload: dict = Depends(get_current_user)):
        if not verify_role(payload, role):
            raise HTTPException(status_code=403, detail=f"{role.value} role required")
        return payload
    return role_checker
