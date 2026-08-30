"""
وحدة توحيد النصوص لغوياً (SRIE Normalization Layer)
تنفذ التنسيق الموحد للحروف العربية والإنجليزية للتحضير لمرحلة Embedding.
"""

import re

def normalize_arabic(text: str) -> str:
    """توحيد الهمزات والربط والتاء المربوطة والتشكيل في النصوص العربية."""
    # إزالة التشكيل
    text = re.sub(r'[\u064B-\u0652]', '', text)
    # توحيد أشكال أ، إ، آ -> ا
    text = re.sub(r'[إأآ]', 'ا', text)
    # توحيد ى -> ي
    text = re.sub(r'ى', 'ي', text)
    # توحيد ؤ، ئ -> ء
    text = re.sub(r'ؤ', 'ء', text)
    text = re.sub(r'ئ', 'ء', text)
    # توحيد ة -> ه (في أواخر الكلمات للبحث المرن)
    text = re.sub(r'ة\b', 'ه', text)
    return text

def normalize_text(text: str, language: str = "mixed") -> str:
    """
    تطبيق التوحيد اللغوي بحسب نوع اللغة المكتشفة.
    """
    if not text:
        return ""

    normalized = text

    if language in ["ar", "mixed"]:
        normalized = normalize_arabic(normalized)

    if language in ["en", "mixed"]:
        # توحيد الأحرف الإنجليزية
        normalized = normalized.lower()

    # تنظيف المسافات الزائدة بعد التوحيد
    normalized = re.sub(r'\s+', ' ', normalized).strip()
    return normalized