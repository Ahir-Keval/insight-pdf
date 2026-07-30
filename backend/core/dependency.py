from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from repositories.document_repository import DocumentRepository
from repositories.user_repository import UserRepository
from services.document_service import DocumentService
from core.security import decode_access_token

bearer_scheme = HTTPBearer()


def get_document_repository():
    return DocumentRepository()


def get_document_service(
    repository: DocumentRepository = Depends(get_document_repository),
):
    return DocumentService(repository)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> dict:
    token = credentials.credentials
    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    user = UserRepository().get_by_id(payload["sub"])
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    return user