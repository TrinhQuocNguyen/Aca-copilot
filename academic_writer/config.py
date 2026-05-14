import os
from dotenv import load_dotenv

load_dotenv()

# --- API Configuration ---
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini").strip().lower()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "YOUR_KEY_HERE")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-lite")

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# --- File Limits ---
MAX_FILE_SIZE_MB = 10
MAX_FILES_PER_USER = 20
MAX_CONTEXT_WORDS = 10000

# --- Usage Limits ---
MONTHLY_TOKEN_LIMIT = 100000

# --- Directory Paths ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
USERS_FILE = os.path.join(BASE_DIR, "users.json")
USAGE_FILE = os.path.join(BASE_DIR, "usage_data.json")

# --- App Metadata ---
APP_TITLE = "AcademicAI Writer"
APP_SUBTITLE = "AI-Powered Scientific Paper Writing Assistant"
UNIVERSITY = "Đại học Văn Hiến"
APP_VERSION = "1.0.0"

# --- Paper Configuration Options ---
PAPER_TYPES = [
    "Research Article",
    "Review Paper",
    "Conference Paper",
    "Thesis Chapter",
    "Literature Review",
]

ACADEMIC_FIELDS = [
    "Computer Science",
    "Education",
    "Business",
    "Engineering",
    "Social Sciences",
    "Medicine",
    "Natural Sciences",
    "Other",
]

LANGUAGE_STYLES = [
    "Formal Academic",
    "IEEE Style",
    "APA Style",
    "Vancouver Style",
]

PAPER_SECTIONS = [
    "Abstract",
    "Introduction",
    "Literature Review",
    "Methodology",
    "Results & Discussion",
    "Conclusion",
    "References",
]

SUPPORTED_FILE_TYPES = [".pdf", ".docx", ".txt", ".xlsx", ".csv"]

# --- Server Configuration ---
SERVER_PORT = 7860
SERVER_HOST = "0.0.0.0"

# --- Ensure directories exist ---
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
