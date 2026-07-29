import fitz
from langchain_text_splitters import RecursiveCharacterTextSplitter
from core.config import settings
from google import genai
import os

client = genai.Client(api_key=settings.GEMINI_API_KEY)
client = genai.Client(api_key=settings.GEMINI_API_KEY)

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
    # Use Google Cloud for embeddings so Render doesn't run out of memory!
    result = client.models.embed_content(
        model="text-embedding-004",
        contents=chunks
    )
    
    embeddings = [e.values for e in result.embeddings]
    print(f"Generated {len(embeddings)} embeddings from Google Cloud!")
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
    
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )
    
    return response.text