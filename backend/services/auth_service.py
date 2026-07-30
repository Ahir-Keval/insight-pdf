from fastapi import HTTPException, status
from repositories.user_repository import UserRepository
from core.security import hash_password, verify_password, create_access_token


class AuthService:
    def __init__(self):
        self.repo = UserRepository()

    def register(self, name: str, email: str, password: str) -> dict:
        existing = self.repo.get_by_email(email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        hashed = hash_password(password)
        user = self.repo.create_user(name, email, hashed)
        token = create_access_token({"sub": user["id"]})
        return {"access_token": token, "token_type": "bearer", "user": user}

    def login(self, email: str, password: str) -> dict:
        user = self.repo.get_by_email(email)
        if not user or not verify_password(password, user["password"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        token = create_access_token({"sub": user["id"]})
        return {"access_token": token, "token_type": "bearer", "user": user}
