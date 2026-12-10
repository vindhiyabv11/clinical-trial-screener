import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()  # must run before langchain/langsmith are imported (LangSmith reads env vars)

BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "data" / "synthetic_clinical_abstracts.json"
SECRETS_DIR = BASE_DIR / "secrets"
STORAGE_DIR = BASE_DIR / "storage"

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
GEMINI_MODEL_STRONG = os.getenv("GEMINI_MODEL_STRONG", GEMINI_MODEL)  
LLM_MIN_INTERVAL = float(os.getenv("LLM_MIN_INTERVAL", "4.5"))  # seconds between calls (15 RPM = 4s)
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Screening rules (assessment rules, not a clinical guideline)
MIN_YEAR = 2015          # include publications from this year onward
MIN_SAMPLE = 50          # include only if total sample size is GREATER than this

# Reliability
MAX_RETRIES = 4
BACKOFF_BASE = 3.0       # seconds; doubles each retry (3, 6, 12)
HTTP_TIMEOUT = 20
LLM_TIMEOUT = 90
MAX_CRITIC_REVISIONS = 2
MAX_HUMAN_ROUNDS = 3

# Retrieval
PUBMED_MAX_RESULTS = 10
RAG_TOP_K = 8
RAG_MIN_SCORE = -1.0     # keep all records; the Eligibility agent does the screening

NCBI_EMAIL = os.getenv("NCBI_EMAIL", "")
NCBI_API_KEY = os.getenv("NCBI_API_KEY", "")
