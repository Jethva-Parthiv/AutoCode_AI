# config.py — Shared Configuration, LLM & Memory Clients

import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
import chromadb

load_dotenv()

# ── PORTKEY CONFIGURATION ─────────────────────────────────────────
portkey_api_key = os.environ.get("PORTKEY_API_KEY")
if not portkey_api_key:
    raise RuntimeError(
        "PORTKEY_API_KEY is not set. Please add PORTKEY_API_KEY=your_key to your .env file."
    )

default_headers = {
    "x-portkey-api-key": portkey_api_key,
}

# Optional Config ID


portkey_config_id = os.environ.get("PORTKEY_CHAT_CONFIG_ID")
if portkey_config_id:
    default_headers["x-portkey-config"] = portkey_config_id

# Target Model (defaults to gpt-4o or env override)
model_name = (
    os.environ.get("PORTKEY_CHAT_MODEL")
    or "gemini-3.5-flash-lite"
)

llm = ChatOpenAI(
    model=model_name,
    base_url="https://api.portkey.ai/v1",
    api_key=portkey_api_key,
    default_headers=default_headers,
    temperature=0,
)

# ── CHROMADB VECTOR MEMORY ────────────────────────────────────────
chroma_client = chromadb.Client()
memory_collection = chroma_client.get_or_create_collection("bug_fixes")
