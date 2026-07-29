from pinecone import Pinecone
from core.config import settings

# Initialize Pinecone Cloud connection
pc = Pinecone(api_key=settings.PINECONE_API_KEY)
index = pc.Index("insight-pdf")

class VectorRepository:
    
    def save_chunks(self, document_id: str, chunks: list, embeddings: list):
        vectors = []
        for i in range(len(chunks)):
            vectors.append({
                "id": f"{document_id}_chunk_{i}",
                "values": embeddings[i],
                "metadata": {"document_id": document_id, "text": chunks[i]}
            })
        
        # Pinecone handles bulk upserts best in batches of 100
        batch_size = 100
        for i in range(0, len(vectors), batch_size):
            index.upsert(vectors=vectors[i:i + batch_size])
            
        print(f"Successfully saved {len(chunks)} chunks to Pinecone Cloud")

    def search(self, question: str, question_embedding: list, document_id: str, limit: int = 15):
        # --- VECTOR SEARCH (Cloud) ---
        response = index.query(
            vector=question_embedding,
            filter={"document_id": document_id},
            top_k=limit,
            include_metadata=True
        )
        
        # Extract the original text chunks from the Cloud Response
        vector_chunks = [match["metadata"]["text"] for match in response["matches"]]
        
        return vector_chunks