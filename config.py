from pathlib import Path

BASE = Path(__file__).parent
SOP_DIR = BASE / "data" / "sops"
INDEX_DIR = BASE / "index"
AUDIT_DB = BASE / "audit.db"

OLLAMA_HOST = "http://localhost:11434"
CHAT_MODEL = "qwen2.5:3b"          # fast on CPU; switch to qwen2.5:7b for better answers
EMBED_MODEL = "nomic-embed-text"

TOP_K = 4
MIN_SIMILARITY = 0.50              # below this, refuse without calling the LLM (tune using eval.py)
