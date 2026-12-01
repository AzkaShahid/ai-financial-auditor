import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DOCUMENTS_DIR = BASE_DIR / "data" / "documents"
EXTRACTED_DIR = BASE_DIR / "data" / "extracted"

TESSERACT_PATH = os.getenv(
    "TESSERACT_PATH",
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

OCR_LANGUAGE = "eng"
OCR_DPI = 300
OCR_TIMEOUT = 60

MIN_TEXT_CHARACTERS = 40
MAX_PDF_SIZE_MB = 20
MAX_PDF_PAGES = 30

DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)

# Day 3 - LLM configuration

OLLAMA_HOST = os.getenv(
    "OLLAMA_HOST",
    "http://localhost:11434"
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen2.5:3b"
)

LLM_TEMPERATURE = 0
LLM_TIMEOUT = 180
LLM_MAX_ATTEMPTS = 2
LLM_CONTEXT_LENGTH = 4096

AUDITS_DIR = BASE_DIR / "data" / "audits"

AUDITS_DIR.mkdir(
    parents=True,
    exist_ok=True
)
# Day 5 — Machine Learning and RAG

HISTORICAL_DIR = BASE_DIR / "data" / "historical"

POLICIES_DIR = BASE_DIR / "data" / "policies"

INTELLIGENCE_DIR = BASE_DIR / "data" / "intelligence"

MODELS_DIR = BASE_DIR / "models"

HISTORICAL_DATA_PATH = (
    HISTORICAL_DIR / "historical_invoices.csv"
)

ANOMALY_MODEL_PATH = (
    MODELS_DIR / "anomaly_model.joblib"
)

EMBEDDING_MODEL = (
    "sentence-transformers/all-MiniLM-L6-v2"
)

ANOMALY_CONTAMINATION = 0.05

RANDOM_STATE = 42

RAG_TOP_K = 4

RAG_MIN_SIMILARITY = 0.25

for directory in [
    HISTORICAL_DIR,
    POLICIES_DIR,
    INTELLIGENCE_DIR,
    MODELS_DIR
]:
    directory.mkdir(
        parents=True,
        exist_ok=True
    )
    
UPLOADS_DIR = BASE_DIR / "data" / "uploads"

UPLOADS_DIR.mkdir(
    parents=True,
    exist_ok=True
)