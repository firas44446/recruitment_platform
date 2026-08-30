"""
إعدادات النظام
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# PostgreSQL Database URL
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgre@localhost:5432/recruitment_db"
)

SECRET_KEY = os.getenv("SECRET_KEY", "super-secret-key-change-me")
UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "uploads/")
MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_SIZE_MB", 10))
ALLOWED_EXTENSIONS = set(os.getenv("ALLOWED_EXTENSIONS", "pdf,doc,docx").split(","))

# ==========================================================
# SRIE Feature Flag Switch: "legacy" | "semantic"
# ==========================================================
MATCHING_ENGINE = os.getenv("MATCHING_ENGINE", "legacy")