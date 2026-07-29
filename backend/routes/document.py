from fastapi import APIRouter, status, Depends, UploadFile, File, BackgroundTasks
from services.document_service import DocumentService
from core.dependency import get_document_service
from schemas.document import (
    DocumentCreate,
    DocumentUpdate,
    DocumentResponse,
    QuestionRequest,
)

document_router = APIRouter()


@document_router.get("/",response_model=list[DocumentResponse])
def get_documents(
    service : DocumentService = Depends(get_document_service),
    page : int = 1,
    limit : int = 10 
):
    return service.get_all_documents(page,limit)

@document_router.get(
    "/{item_id}",
    response_model=DocumentResponse,
)
def get_document(
    item_id: str,
    service: DocumentService = Depends(get_document_service),
):
    return service.get_document(item_id)
 
# @document_router.get("/")
# async def get_documents(
#     page : int = 1,
#     limit : int = 10 
# ):
#     return {
#         "page" : page,
#         "limit" : limit 
#     }
 
@document_router.post(
    "/",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_document(
    document: DocumentCreate,
    service: DocumentService = Depends(get_document_service),
):
    return service.create_document(document)

@document_router.put(
    "/{item_id}",
    response_model=DocumentResponse,
)
def update_document(
    item_id: str,
    document: DocumentUpdate,
    service: DocumentService = Depends(get_document_service),
):
    return service.update_document(item_id, document)

@document_router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_document(
    item_id: str,
    service: DocumentService = Depends(get_document_service),
):
    service.delete_document(item_id)

@document_router.post(
    "/{item_id}/upload",
    response_model=DocumentResponse,
)
def upload_document_file(
    item_id: str,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    service: DocumentService = Depends(get_document_service),
):
    return service.upload_file_for_document(item_id, file, background_tasks)

@document_router.post("/{item_id}/ask")
def ask_document_question(
    item_id: str,
    request: QuestionRequest,
    service: DocumentService = Depends(get_document_service),
):
    return service.ask_question(item_id,request.question)