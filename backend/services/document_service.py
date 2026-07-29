import os
import shutil
from fastapi import UploadFile, BackgroundTasks
from services.document_processor import extract_text_from_pdf,chunk_text,get_embeddings,generate_answer
from exceptions.document import DocumentNotFoundException
from repositories.document_repository import DocumentRepository
from repositories.vector_repository import VectorRepository

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


class DocumentService:

    def __init__(self, repository: DocumentRepository):
        self.repository = repository

    def get_all_documents(self, page: int, limit: int):
        skip = (page - 1) * limit
        return self.repository.get_all_documents(skip, limit)

    def get_document(self, document_id: str):
        document = self.repository.get_document_by_id(document_id)
        if not document:
            raise DocumentNotFoundException()
        return document

    def create_document(self, document):
        return self.repository.create_document(
            document.model_dump()
        )

    def update_document(self, document_id, document):
        updated_document = self.repository.update_document(
            document_id,
            document.model_dump(exclude_unset=True),
        )

        if updated_document is None:
            raise DocumentNotFoundException()

        return updated_document

    def delete_document(self, document_id):
        deleted = self.repository.delete_document(document_id)

        if deleted == 0:
            raise DocumentNotFoundException()

    def process_document_background(self, document_id: str, file_path: str):
        try:
            extracted_text = extract_text_from_pdf(file_path)
            chunks = chunk_text(extracted_text)
            
            if chunks:
                embeddings = get_embeddings(chunks)
                vector_repo = VectorRepository()
                vector_repo.save_chunks(document_id,chunks,embeddings)
            else:
                print(f"No readable text found in document {document_id}")
            
            # Update document to processed
            self.repository.update_document(
                document_id,
                {"is_processed": True}
            )
        except Exception as e:
            print(f"Error processing document {document_id}: {e}")

    def upload_file_for_document(self, document_id: str, file: UploadFile, background_tasks: BackgroundTasks):
        # 1. Check if document exists
        document = self.repository.get_document_by_id(document_id)
        if not document:
            raise DocumentNotFoundException()

        # 2. Define file path
        file_name = f"{document_id}_{file.filename}"
        file_path = os.path.join(UPLOAD_DIR, file_name)

        # 3. Save the file to disk
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        background_tasks.add_task(self.process_document_background, document_id, file_path)

        # 4. Update the document in MongoDB
        file_url = f"/uploads/{file_name}"
        updated_document = self.repository.update_document(
            document_id,
            {"file_url": file_url}
        )

        return updated_document
    def ask_question(self, document_id:str,question:str):
        
        document = self.repository.get_document_by_id(document_id)
        
        if not document:
            raise DocumentNotFoundException
            
        history = document.get("chats", [])
        
        question_embedding = get_embeddings([question])[0]
        
        vector_repo = VectorRepository()
        relevant_chunks = vector_repo.search(question, question_embedding, document_id)
        
        if not relevant_chunks:
            return {"answer": "I could not find any readable text for this document. Did you upload a PDF?"}
            
        answer = generate_answer(question,relevant_chunks, history)
        
        new_chats = history + [
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer}
        ]
        self.repository.update_document(document_id, {"chats": new_chats})
        
        return {"answer" : answer}