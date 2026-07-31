import re
import fitz

def extract_text(filepath):
    with fitz.open(filepath) as doc:
        return "".join([page.get_text() for page in doc])

from langchain_text_splitters import RecursiveCharacterTextSplitter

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
        enriched_chunks.append(f"[Document Section {i + 1} of {total}]\n{chunk}")
    return enriched_chunks

filepath = "/home/odoo/Downloads/insight-pdf/backend/uploads/6a69923fe0cfaa213a68b6e6_internship_evaluation_100_questions.txt.pdf"
text = extract_text(filepath)
raw_chunks = chunk_text(text)

question = "what is the question number 1?"
q_words = set(re.findall(r'\b\w+\b', question.lower()))
stopwords = {"what", "are", "the", "for", "is", "a", "an", "to", "of", "in", "and", "or", "how", "why", "can", "you", "tell", "me", "this"}
q_words = q_words - stopwords

numbers_in_q = [w for w in q_words if w.isdigit()]
q_clean = re.sub(r'[^\w\s]', '', question.lower()).strip()

keyword_chunks = []
if q_words:
    scores = []
    for chunk in raw_chunks:
        chunk_lower = chunk.lower()
        c_words_set = set(re.findall(r'\b\w+\b', chunk_lower))
        
        score = sum(1 for w in q_words if w in c_words_set)
        
        if score > 0:
            for num in numbers_in_q:
                if num in c_words_set:
                    score += 5
                    if re.search(fr'\b(question|q)\s*{num}\b', chunk_lower) or re.search(fr'\b{num}\s*[\.\)\]\-\:]', chunk_lower):
                        score += 20
            if len(q_clean.split()) > 1 and q_clean in chunk_lower:
                score += 50
        scores.append((score, chunk))
    
    scores.sort(key=lambda x: x[0], reverse=True)
    keyword_chunks = [c for s, c in scores[:3] if s > 0]
    
for i, c in enumerate(keyword_chunks):
    print(f"--- Top Keyword Chunk {i+1} ---")
    print(c[:500])
    print("-----------------------------\n")
