import sys, os
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from services.document_service import DocumentService
from repositories.document_repository import DocumentRepository
from fastapi import UploadFile
import io

class MockRepo:
    def get_document_by_id(self, doc_id):
        return {"_id": doc_id}
    def update_document(self, doc_id, data):
        return {"_id": doc_id, **data}

class MockFile:
    def __init__(self, filename):
        self.filename = filename
        self.file = open(filename, "rb")

service = DocumentService(MockRepo())
file = MockFile("/home/odoo/Downloads/fastapi-practice/backend/uploads/6a6733a35fc16fcc0286dec2_Code of Ethics for Software Engineers.pdf")
try:
    service.upload_file_for_document("test_doc_id", file)
    print("Success")
except Exception as e:
    import traceback
    traceback.print_exc()
