import fitz
import io
from docx import Document as DocxDocument
from openpyxl import load_workbook
from pptx import Presentation
from langchain_text_splitters import RecursiveCharacterTextSplitter
import requests
from fastembed import TextEmbedding
from core.config import settings

# EXTREMELY STRICT MEMORY LIMITS FOR RENDER FREE TIER
# threads=1 prevents ONNX from spawning multiple CPU threads and consuming all RAM
embedding_model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5", threads=1)


def extract_text(file_bytes: bytes, filename: str) -> str:
    ext = filename.rsplit(".", 1)[-1].lower()
    print(f"Extracting text from .{ext} file: {filename}")

    if ext == "pdf":
        with fitz.open(stream=file_bytes, filetype="pdf") as doc:
            return "".join([page.get_text() for page in doc])

    elif ext == "docx":
        doc = DocxDocument(io.BytesIO(file_bytes))
        parts = []
        for para in doc.paragraphs:
            if para.text.strip():
                parts.append(para.text)
        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    parts.append(row_text)
        return "\n".join(parts)

    elif ext == "xlsx":
        wb = load_workbook(io.BytesIO(file_bytes), data_only=True)
        parts = []
        for sheet in wb.worksheets:
            parts.append(f"[Sheet: {sheet.title}]")
            for row in sheet.iter_rows(values_only=True):
                row_text = " | ".join(str(c) for c in row if c is not None)
                if row_text.strip():
                    parts.append(row_text)
        return "\n".join(parts)

    elif ext == "pptx":
        prs = Presentation(io.BytesIO(file_bytes))
        parts = []
        for i, slide in enumerate(prs.slides):
            parts.append(f"[Slide {i + 1}]")
            for shape in slide.shapes:
                if shape.has_text_frame:
                    for para in shape.text_frame.paragraphs:
                        text = para.text.strip()
                        if text:
                            parts.append(text)
        return "\n".join(parts)

    elif ext == "txt":
        return file_bytes.decode("utf-8", errors="ignore")

    else:
        raise ValueError(f"Unsupported file type: .{ext}. Supported types: pdf, docx, xlsx, pptx, txt")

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
    
    import json
    
    # Try models in order — if one is removed by Groq, fall back to the next
    groq_models = [
        "llama-3.1-8b-instant",
        "llama-3.3-70b-versatile",
        "llama3-8b-8192",
        "gemma2-9b-it",
    ]
    
    last_error = None
    for model in groq_models:
        try:
            resp = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.GROQ_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.3,
                    "stream": True
                },
                timeout=60,
                stream=True
            )
            resp.raise_for_status()
            print(f"Successfully used Groq model: {model} (streaming)")
            for line in resp.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    if line.startswith('data: ') and line != 'data: [DONE]':
                        try:
                            data = json.loads(line[6:])
                            if data['choices'][0]['delta'].get('content'):
                                yield data['choices'][0]['delta']['content']
                        except Exception as e:
                            print(f"Error parsing stream chunk: {e}")
            return # Exit after successful stream
        except Exception as e:
            print(f"Groq model {model} failed: {e}, trying next...")
            last_error = e
            continue
    
    raise Exception(f"All Groq models failed. Last error: {last_error}")