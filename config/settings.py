import os
from pathlib import Path


class Settings:
    BASE_DIR = Path(__file__).resolve().parents[1]
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", str(BASE_DIR / "uploads"))
    DATABASE_PATH = os.getenv("DATABASE_PATH", str(BASE_DIR / "database" / "validation_api.db"))
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    PROCESSING_ASYNC = os.getenv("PROCESSING_ASYNC", "true").lower() == "true"
