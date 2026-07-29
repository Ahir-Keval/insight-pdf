import chromadb
from rank_bm25 import BM25Okapi

chroma_client = chromadb.PersistentClient(path="./chroma_db")

vector_collection = chroma_client.get_or_create_collection(name="document_chunks")

class VectorRepository:
    
    def save_chunks(self,document_id: str,chunks: list, embeddings: list):
        chunk_ids = [f"{document_id}_chunk_{i}" for i in range(len(chunks))]
        
        metadatas = [{"document_id": document_id} for _ in chunks]
        
        vector_collection.add(
            ids=chunk_ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=metadatas
        )
        print(f"Successfully saved {len(chunks)} chunks to ChromaDB")

    def search(self, question: str, question_embedding: list, document_id: str, limit: int = 30):
        # --- 1. VECTOR SEARCH (Meaning) ---
        vector_results = vector_collection.query(
            query_embeddings=[question_embedding],
            n_results=limit,
            where={"document_id": document_id}
        )
        vector_chunks = vector_results["documents"][0] if (vector_results["documents"] and vector_results["documents"][0]) else []
        
        # --- 2. KEYWORD SEARCH (BM25) ---
        # Fetch all chunks for this document directly from ChromaDB
        all_docs = vector_collection.get(where={"document_id": document_id})
        all_chunks = all_docs["documents"] if all_docs["documents"] else []
        
        keyword_chunks = []
        if all_chunks:
            import re
            # Tokenize chunks: split letters and numbers, ignore punctuation/newlines
            tokenized_chunks = [re.findall(r'[a-z]+|\d+', chunk.lower()) for chunk in all_chunks]
            bm25 = BM25Okapi(tokenized_chunks)
            
            # Tokenize the user's question
            tokenized_query = re.findall(r'[a-z]+|\d+', question.lower())
            
            # Get the top exact-match chunks
            keyword_chunks = bm25.get_top_n(tokenized_query, all_chunks, n=limit)
            
        # --- 3. HYBRID MERGE ---
        # Combine both lists and remove duplicates using a Python set
        hybrid_chunks = list(set(vector_chunks + keyword_chunks))
        
        # Sort them chronologically so the LLM reads them in order
        hybrid_chunks.sort()
        
        return hybrid_chunks