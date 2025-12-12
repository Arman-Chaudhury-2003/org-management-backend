from fastapi import APIRouter
from app.models.admin import AdminLoginIn, TokenOut
from app.services.auth_service import admin_login

router = APIRouter(prefix="/admin", tags=["Admin"])

##kaffi untoi tai we login per user with bearer token 
@router.post("/login", response_model=TokenOut)
def login(payload: AdminLoginIn):
    token = admin_login(payload.email, payload.password)
    return TokenOut(access_token=token)
