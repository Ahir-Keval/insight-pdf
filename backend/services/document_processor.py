import fitz
from langchain_text_splitters import RecursiveCharacterTextSplitter
import requests
from fastembed import TextEmbedding
from core.config import settings

# EXTREMELY STRICT MEMORY LIMITS FOR RENDER FREE TIER
# threads=1 prevents ONNX from spawning multiple CPU threads and consuming all RAM
embedding_model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5", threads=1)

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
    print(f"Generating {len(chunks)} embeddings locally with strict memory limits...")
    # batch_size=2 keeps RAM usage incredibly low during generation
    embedding_generator = embedding_model.embed(chunks, batch_size=2)
    embeddings = [vec.tolist() for vec in embedding_generator]
    
    print(f"Successfully generated {len(embeddings)} embeddings without crashing!")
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
    
    # Groq API - free, fast, no billing needed
    resp = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {settings.GROQ_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "mixtral-8x7b-32768",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.3
        },
        timeout=60
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]