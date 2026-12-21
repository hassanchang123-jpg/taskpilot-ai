import os
from dotenv import load_dotenv

load_dotenv()

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434"
)

LLM_MODEL = os.getenv(
    "LLM_MODEL",
    "qwen2.5:latest"
)

EMBED_MODEL = os.getenv(
    "EMBED_MODEL",
    "nomic-embed-text:latest"
)
