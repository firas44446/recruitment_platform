"""
وحدة التعرف على لغة السيرة الذاتية (SRIE Language Detection Layer)
"""

import re

def detect_language(text: str) -> dict:
    """
    تحديد ما إذا كان النص عربياً، إنجليزياً، أو مختلطاً (Mixed).
    """
    if not text:
        return {"language": "unknown", "ar_ratio": 0.0, "en_ratio": 0.0}

    arabic_chars = len(re.findall(r'[\u0600-\u06FF]', text))
    english_chars = len(re.findall(r'[a-zA-Z]', text))
    total_letters = arabic_chars + english_chars

    if total_letters == 0:
        return {"language": "unknown", "ar_ratio": 0.0, "en_ratio": 0.0}

    ar_ratio = arabic_chars / total_letters
    en_ratio = english_chars / total_letters

    if ar_ratio > 0.7:
        lang = "ar"
    elif en_ratio > 0.7:
        lang = "en"
    else:
        lang = "mixed"

    return {
        "language": lang,
        "ar_ratio": round(ar_ratio, 2),
        "en_ratio": round(en_ratio, 2)
    }