import os
import shutil
from fastapi import UploadFile, BackgroundTasks
from fastapi.responses import StreamingResponse
from services.document_processor import extract_text, chunk_text, get_embeddings, generate_answer
from exceptions.document import DocumentNotFoundException
from repositories.document_repository import DocumentRepository
from repositories.vector_repository import VectorRepository

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


class DocumentService:

    def __init__(self, repository: DocumentRepository):
        self.repository = repository

    def get_all_documents(self, page: int, limit: int, user_id: str):
        skip = (page - 1) * limit
        return self.repository.get_all_documents(skip, limit, user_id)

    def get_document(self, document_id: str, user_id: str):
        document = self.repository.get_document_by_id(document_id, user_id)
        if not document:
            raise DocumentNotFoundException()
        return document

    def create_document(self, document, user_id: str):
        data = document.model_dump()
        data["user_id"] = user_id
        return self.repository.create_document(data)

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

    def process_document_background(self, document_id: str, extracted_text: str):
        try:
            chunks = chunk_text(extracted_text)
            
            if chunks:
                embeddings = get_embeddings(chunks)
                vector_repo = VectorRepository()
                vector_repo.save_chunks(document_id,chunks,embeddings)
            else:
                print(f"No readable text found in document {document_id}")
            
            # Update document to processed and store chunks for hybrid search
            self.repository.update_document(
                document_id,
                {"is_processed": True, "raw_chunks": chunks}
            )
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            print(f"Error processing document {document_id}:\n{error_trace}")
            self.repository.update_document(
                document_id,
                {"is_processed": True, "title": f"ERROR: {str(e)[:50]}..."}
            )

    def upload_file_for_document(self, document_id: str, file: UploadFile, background_tasks: BackgroundTasks, user_id: str):
        # 1. Check if document exists and belongs to this user
        document = self.repository.get_document_by_id(document_id, user_id)
        if not document:
            raise DocumentNotFoundException()

        # 2. Extract text in-memory directly from the upload stream!
        file_bytes = file.file.read()
        extracted_text = extract_text(file_bytes, file.filename or "document.pdf")
        
        # 3. Send text to background worker to create vectors
        background_tasks.add_task(self.process_document_background, document_id, extracted_text)

        # 4. Update the document in MongoDB
        updated_document = self.repository.update_document(
            document_id,
            {"file_url": None}
        )

        return updated_document
    def ask_question(self, document_id: str, question: str, user_id: str):
        
        document = self.repository.get_document_by_id(document_id, user_id)
        
        if not document:
            raise DocumentNotFoundException
            
        history = document.get("chats", [])
        # Truncate history to prevent context window overflow (last 5 interactions)
        history_for_prompt = history[-10:] if len(history) > 10 else history
        
        question_embedding = get_embeddings([question])[0]
        
        vector_repo = VectorRepository()
        vector_chunks = vector_repo.search(question, question_embedding, document_id, limit=8)
        
        # Simple Local Hybrid (Keyword) Search
        keyword_chunks = []
        raw_chunks = document.get("raw_chunks", [])
        if raw_chunks:
            import re
            q_words = set(re.findall(r'\b\w+\b', question.lower()))
            stopwords = {"what", "are", "the", "for", "is", "a", "an", "to", "of", "in", "and", "or", "how", "why", "can", "you", "tell", "me", "this"}
            q_words = q_words - stopwords
            
            # Extract numbers directly from the question (handles "q2" -> "2")
            numbers_in_q = list(set(re.findall(r'\d+', question)))
            q_clean = re.sub(r'[^\w\s]', '', question.lower()).strip()
            
            if q_words or numbers_in_q:
                scores = []
                for chunk in raw_chunks:
                    chunk_lower = chunk.lower()
                    c_words_set = set(re.findall(r'\b\w+\b', chunk_lower))
                    
                    # 1 point for every unique query word present
                    score = sum(1 for w in q_words if w in c_words_set)
                    
                    # Bonus for numbers (no longer relies on standalone words)
                    for num in numbers_in_q:
                        # Big bonus if "question 3", "3.", "3)", "Q3" is in chunk
                        if re.search(fr'\b(question|q)\s*{num}\b', chunk_lower) or re.search(fr'\b{num}\s*[\.\)\]\-\:]', chunk_lower):
                            score += 25
                        elif num in c_words_set or f"q{num}" in c_words_set:
                            score += 5
                            
                    # Huge bonus for exact phrase
                    if len(q_clean.split()) > 1 and q_clean in chunk_lower:
                        score += 50
                        
                    scores.append((score, chunk))
                
                scores.sort(key=lambda x: x[0], reverse=True)
                keyword_chunks = [c for s, c in scores[:3] if s > 0]
                
        # Combine chunks without duplicates
        relevant_chunks = []
        seen = set()
        for chunk in keyword_chunks + vector_chunks:
            if chunk not in seen:
                relevant_chunks.append(chunk)
                seen.add(chunk)
                
        relevant_chunks = relevant_chunks[:8]
        
        if not relevant_chunks:
            def empty_stream():
                yield "I could not find any readable text for this document. Did you upload a valid file?"
            return StreamingResponse(empty_stream(), media_type="text/plain")
            
        def answer_stream():
            full_answer = ""
            for chunk in generate_answer(question, relevant_chunks, history_for_prompt):
                full_answer += chunk
                yield chunk
                
            new_chats = history + [
                {"role": "user", "content": question},
                {"role": "assistant", "content": full_answer}
            ]
            self.repository.update_document(document_id, {"chats": new_chats})
            
        return StreamingResponse(answer_stream(), media_type="text/plain")