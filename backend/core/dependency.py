from repositories.document_repository import DocumentRepository
from services.document_service import DocumentService
from fastapi import Depends


def get_document_repository():
    return DocumentRepository()


def get_document_service(
    repository: DocumentRepository = Depends(get_document_repository),
):
    return DocumentService(repository)