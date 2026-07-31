from fastapi import APIRouter, status, Depends, UploadFile, File, BackgroundTasks
from services.document_service import DocumentService
from core.dependency import get_document_service, get_current_user
from schemas.document import (
    DocumentCreate,
    DocumentUpdate,
    DocumentResponse,
    QuestionRequest,
)

document_router = APIRouter()


@document_router.get("/", response_model=list[DocumentResponse])
def get_documents(  
    service: DocumentService = Depends(get_document_service),
    current_user: dict = Depends(get_current_user),
    page: int = 1,
    limit: int = 10
):
    return service.get_all_documents(page, limit, current_user["id"])


@document_router.get("/{item_id}", response_model=DocumentResponse)
def get_document(
    item_id: str,
    service: DocumentService = Depends(get_document_service),
    current_user: dict = Depends(get_current_user),
):
    return service.get_document(item_id, current_user["id"])


@document_router.post("/", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def create_document(
    document: DocumentCreate,
    service: DocumentService = Depends(get_document_service),
    current_user: dict = Depends(get_current_user),
):
    return service.create_document(document, current_user["id"])


@document_router.put("/{item_id}", response_model=DocumentResponse)
def update_document(
    item_id: str,
    document: DocumentUpdate,
    service: DocumentService = Depends(get_document_service),
    current_user: dict = Depends(get_current_user),
):
    return service.update_document(item_id, document)


@document_router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    item_id: str,
    service: DocumentService = Depends(get_document_service),
    current_user: dict = Depends(get_current_user),
):
    service.delete_document(item_id)


@document_router.post("/{item_id}/upload", response_model=DocumentResponse)
def upload_document_file(
    item_id: str,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    service: DocumentService = Depends(get_document_service),
    current_user: dict = Depends(get_current_user),
):
    return service.upload_file_for_document(item_id, file, background_tasks, current_user["id"])


@document_router.post("/{item_id}/ask")
def ask_document_question(
    item_id: str,
    request: QuestionRequest,
    service: DocumentService = Depends(get_document_service),
    current_user: dict = Depends(get_current_user),
):
    return service.ask_question(item_id, request.question, current_user["id"])