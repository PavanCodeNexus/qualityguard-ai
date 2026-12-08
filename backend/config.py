"""
QualityGuard AI - Configuration Module
Loads all settings from environment variables with safe defaults.
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Flask
    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "qualityguard-dev-secret-key")
    DEBUG = os.getenv("FLASK_DEBUG", "1") == "1"
    PORT = int(os.getenv("FLASK_PORT", 5000))

    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///qualityguard.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Gemini AI
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GEMINI_REASONING_MODEL = os.getenv("GEMINI_REASONING_MODEL", "gemini-2.0-flash")
    GEMINI_FAST_MODEL = os.getenv("GEMINI_FAST_MODEL", "gemini-2.0-flash")

    # Fallback model chain (tried in order if primary is unavailable)
    GEMINI_MODEL_FALLBACKS = [
        os.getenv("GEMINI_REASONING_MODEL", "gemini-2.0-flash"),
        os.getenv("GEMINI_FAST_MODEL", "gemini-2.0-flash"),
        "gemini-1.5-flash",
        "gemini-1.5-pro",
    ]

    # Paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    PROJECT_ROOT = os.path.dirname(BASE_DIR)
    CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", os.path.join(PROJECT_ROOT, "data", "chroma_db"))
    MODELS_DIR = os.getenv("MODELS_DIR", os.path.join(PROJECT_ROOT, "models"))
    REPORTS_DIR = os.getenv("REPORTS_DIR", os.path.join(PROJECT_ROOT, "reports"))
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", os.path.join(PROJECT_ROOT, "data", "uploads"))
    DATASETS_DIR = os.path.join(PROJECT_ROOT, "data", "datasets")

    MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_SIZE_MB", 50))
    MAX_CONTENT_LENGTH = MAX_UPLOAD_SIZE_MB * 1024 * 1024

    ALLOWED_UPLOAD_EXTENSIONS = {"pdf", "txt", "csv"}

    # Rate limiting
    RATELIMIT_DEFAULT = "200 per day;50 per hour"
    GEMINI_RATE_LIMIT = "30 per minute"

    @classmethod
    def ensure_directories(cls):
        """Create all required directories."""
        for d in [cls.CHROMA_DB_PATH, cls.MODELS_DIR, cls.REPORTS_DIR,
                  cls.UPLOAD_FOLDER, cls.DATASETS_DIR]:
            os.makedirs(d, exist_ok=True)
