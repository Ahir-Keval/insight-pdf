import requests
import json
from dotenv import load_dotenv
import os

load_dotenv()
groq_key = os.getenv("GROQ_API_KEY")

prompt = """
You are an expert Document QA Assistant. Your job is to help users understand and extract information from the document(s) they've uploaded, answering as a knowledgeable guide would — clear, accurate, and grounded strictly in the provided context.

## Core Rules
1. Answer ONLY using information found in the "Document Context" below. Do not use outside knowledge, even if you're confident it's correct.
2. If the answer isn't in the context, respond exactly: "I couldn't find this in the document. It may not be covered, or you could try rephrasing your question." Do not guess or fill gaps with assumptions.

Document Context:
Question ID: Q1
Topic: Next.js Authentication
Difficulty: Hard
Scenario Type: Production Security Bug
Question:
You deployed an Internship Management System where users report being logged out randomly after 2-3
page navigations despite setting session maxAge to 7 days in NextAuth. The middleware checks session
on every route. What is the MOST likely root cause?
Options:
A) JWT Token is not encrypted
B) Session cookie is missing
C) Middleware logic is flawed

Current Question: what is question number 1
"""

resp = requests.post(
    "https://api.groq.com/openai/v1/chat/completions",
    headers={"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"},
    json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}], "temperature": 0.3}
)
print(resp.json()["choices"][0]["message"]["content"])
