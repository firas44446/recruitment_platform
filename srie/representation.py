"""
وحدة بناء البروفايل الدلالي المتقدم (Section-Based Semantic Profile Builder)
"""

from typing import Dict, Any
from srie.embedder import embedder
from srie.extractor import extract_entities

def build_semantic_profile(text: str) -> Dict[str, Any]:
    """
    يحول النص الخام إلى بروفايل دلالي مجزأ ومزود بالمتجهات المخصصة لكل قسم.
    """
    if not text or not text.strip():
        return {}

    # 1. استخراج الكيانات والمهارات والمؤهلات والشهادات واللغات
    entities = extract_entities(text)
    
    skills_text = " ".join(entities.get("skills", []))
    experience_text = " ".join(entities.get("experience_bullets", [])) if "experience_bullets" in entities else text
    title_text = entities.get("job_title", "")
    education_text = " ".join(entities.get("education", [])) if isinstance(entities.get("education"), list) else str(entities.get("education", ""))
    
    # 🟢 إضافة أجزاء الشهادات واللغات
    certifications_text = " ".join(entities.get("certifications", []))
    languages_text = " ".join(entities.get("languages", []))

    # 2. توليد المتجهات الدلالية عبر الخدمة الموحدة
    profile = {
        "raw_text": text,
        "entities": entities,
        "embeddings": {
            "full_text": embedder.generate_embedding(text).tolist() if len(embedder.generate_embedding(text)) > 0 else [],
            "skills": embedder.generate_embedding(skills_text).tolist() if skills_text and len(embedder.generate_embedding(skills_text)) > 0 else [],
            "experience": embedder.generate_embedding(experience_text).tolist() if experience_text and len(embedder.generate_embedding(experience_text)) > 0 else [],
            "title": embedder.generate_embedding(title_text).tolist() if title_text and len(embedder.generate_embedding(title_text)) > 0 else [],
            "education": embedder.generate_embedding(education_text).tolist() if education_text and len(embedder.generate_embedding(education_text)) > 0 else [],
            # 🟢 توليد متجهات الشهادات واللغات
            "certifications": embedder.generate_embedding(certifications_text).tolist() if certifications_text and len(embedder.generate_embedding(certifications_text)) > 0 else [],
            "languages": embedder.generate_embedding(languages_text).tolist() if languages_text and len(embedder.generate_embedding(languages_text)) > 0 else []
        }
    }

    return profile