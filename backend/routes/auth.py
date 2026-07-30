from fastapi import APIRouter, status
from schemas.user import UserRegister, UserLogin, TokenResponse
from services.auth_service import AuthService

auth_router = APIRouter()
auth_service = AuthService()


@auth_router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(body: UserRegister):
    return auth_service.register(body.name, body.email, body.password)


@auth_router.post("/login", response_model=TokenResponse)
def login(body: UserLogin):
    return auth_service.login(body.email, body.password)
