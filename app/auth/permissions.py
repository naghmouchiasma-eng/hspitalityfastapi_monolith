# permissions.py
from security import RoleEnum, verify_role

def is_admin(payload: dict) -> bool:
    return verify_role(payload, RoleEnum.admin)

def is_manager(payload: dict) -> bool:
    return verify_role(payload, RoleEnum.manager)

def is_user(payload: dict) -> bool:
    return verify_role(payload, RoleEnum.user)
