from config import MATCHING_ENGINE

CURRENT_ENGINE = MATCHING_ENGINE

# استخدام نموذج خفيف ومستقر جداً لتجاوز مشكلات التنزيل البطرق
DEFAULT_SBERT_MODEL = "all-MiniLM-L6-v2"
FALLBACK_SBERT_MODEL = "all-MiniLM-L6-v2"

MIN_SEMANTIC_THRESHOLD = 0.70
DISCOVERY_THRESHOLD = 0.60


SECTION_WEIGHTS = {
    "skills": 0.40,        # المهارات التقنية والفرعية
    "experience": 0.35,    # الخبرات والمهام العملية
    "title": 0.15,         # المسمى الوظيفي
    "education": 0.10      # التعليم والشهادات
}