
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATABASE_PATH = BASE_DIR / "data" / "healthcare.duckdb"

OLLAMA_HOST = "http://localhost:11434"
OLLAMA_MODEL = "qwen2.5-coder:1.5b"

LLM_TEMPERATURE = 0.0
LLM_CONTEXT_SIZE = 2048
LLM_TIMEOUT = 120

MAX_QUERY_ROWS = 1000

ALLOWED_AI_TABLES = {
    "reporting.claim_summary"
}
