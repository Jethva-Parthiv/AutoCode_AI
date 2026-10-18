# config.py — Shared Configuration, LLM & Memory Clients

import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
import chromadb

load_dotenv()

# ── LLM INSTANCE ──────────────────────────────────────────────────
_groq_key = os.environ.get("GROQ_API_KEY")
if not _groq_key:
    raise RuntimeError(
        "GROQ_API_KEY is not set. Please add GROQ_API_KEY=your_key to your .env file."
    )

llm = ChatGroq(
    model=os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b"),
    temperature=0
)

# ── CHROMADB VECTOR MEMORY ────────────────────────────────────────
chroma_client = chromadb.Client()
memory_collection = chroma_client.get_or_create_collection("bug_fixes")

