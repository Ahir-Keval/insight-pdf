import fitz
from langchain_text_splitters import RecursiveCharacterTextSplitter
from core.config import settings
import google.generativeai as genai
import os

genai.configure(api_key=settings.GEMINI_API_KEY)

def extract_text_from_pdf(file_bytes: bytes) -> str:
    with fitz.open(stream=file_bytes, filetype="pdf") as docs:
        return "".join([page.get_text() for page in docs])

def chunk_text(text: str) -> list:
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=2000,
        chunk_overlap=400,
        separators=["\n\n", "\n", " ", ""]
    )
    raw_chunks = text_splitter.split_text(text)
    
    enriched_chunks = []
    total = len(raw_chunks)
    for i, chunk in enumerate(raw_chunks):
        enriched_text = f"[Document Section {i + 1} of {total}]\n{chunk}"
        enriched_chunks.append(enriched_text)
        
    print(f"Created {len(enriched_chunks)} semantic chunks")
    return enriched_chunks

# Authentication with Google

def get_embeddings(chunks: list) -> list:
    print(f"Generating {len(chunks)} embeddings individually to bypass batch API limits...")
    embeddings = []
    
    for i, chunk in enumerate(chunks):
        # We process one by one because the Google batch_embed endpoint is known to throw 404 on some API keys
        try:
            result = genai.embed_content(
                model="models/text-embedding-004",
                content=chunk
            )
            embeddings.append(result['embedding'])
        except Exception as e:
            print(f"Fallback to embedding-001 for chunk {i}...")
            result = genai.embed_content(
                model="models/embedding-001",
                content=chunk
            )
            embeddings.append(result['embedding'])
            
    print(f"Successfully generated {len(embeddings)} embeddings!")
    return embeddings

def generate_answer(question: str, context_chunks: list, history: list = []) -> str:
    context_text = "\n\n".join(context_chunks)
    
    history_text = ""
    for msg in history:
        role = "User" if msg.get("role") == "user" else "AI"
        history_text += f"{role}: {msg.get('content')}\n"
    
    prompt = f"""
    You are an expert Document QA assistant. Use ONLY the following context to answer the user's question. If the context does not contain the answer, politely say "I cannot find answer in this document." 
    Make sure answers are detailed and satisfy every requirement of the asked question.
    
    Previous Conversation:
    {history_text}
    
    Document Context:
    {context_text}
    
    Current Question: {question} 
    """
    
    model = genai.GenerativeModel('gemini-1.5-flash')
    response = model.generate_content(prompt)
    
    return response.text