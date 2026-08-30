"""
srie/matcher.py
وحدة المطابقة الموحدة الذكية في المعمارية الجديدة (Next-Gen Unified Engine)
مدعومة بطبقة الذكاء الاصطناعي القابل للشرح (Explainable AI - XAI)
"""

import string
from typing import Dict, Any, List, Optional
import numpy as np
from sentence_transformers import util

from srie.embedder import embedder
from srie.representation import build_semantic_profile

# استيراد محرك الجراف إذا كان متوفراً
try:
    from srie.skill_graph import skill_graph_engine
except ImportError:
    skill_graph_engine = None

def normalize_skill(skill: str) -> str:
    if not skill:
        return ""
    return skill.strip().lower().translate(str.maketrans('', '', string.punctuation))

def calculate_skills_match(candidate_skills: list, job_skills: list):
    clean_candidate = {normalize_skill(s) for s in candidate_skills if s}
    clean_job = {normalize_skill(s) for s in job_skills if s}

    if not clean_job:
        return 0.0, [], 0

    matched = clean_candidate.intersection(clean_job)
    match_ratio = len(matched) / len(clean_job)
    return round(match_ratio, 2), list(matched), len(matched)

def calculate_cert_score(cand_certs: List[str], req_certs: List[str]) -> float:
    if not req_certs:
        return 1.0
    if not cand_certs:
        return 0.0

    matched = 0
    cand_certs_lower = [c.lower() for c in cand_certs]
    for req in req_certs:
        req_lower = req.lower()
        if any(req_lower in c or c in req_lower for c in cand_certs_lower):
            matched += 1
            
    return round(matched / len(req_certs), 4)

def calculate_lang_score(cand_langs: List[str], req_langs: List[str]) -> float:
    if not req_langs:
        return 1.0
    if not cand_langs:
        return 0.0

    matched = 0
    cand_langs_lower = [l.lower() for l in cand_langs]
    for req in req_langs:
        req_lower = req.lower()
        if any(req_lower in l or l in req_lower for l in cand_langs_lower):
            matched += 1

    return round(matched / len(req_langs), 4)

DEGREE_LEVELS = {
    "high school": 1, "الثانوية": 1,
    "diploma": 2, "دبلوم": 2,
    "bachelor": 3, "بكالوريوس": 3, "degree": 3,
    "master": 4, "ماجستير": 4,
    "phd": 5, "دكتوراه": 5
}

def calculate_education_score(candidate_degrees: list, required_degree: str) -> float:
    """
    حساب درجة ملاءمة المؤهل العلمي (من 0.0 إلى 1.0)
    """
    if not required_degree:
        return 1.0

    req_level = 0
    req_lower = str(required_degree).lower()
    for deg, lvl in DEGREE_LEVELS.items():
        if deg in req_lower:
            req_level = max(req_level, lvl)

    if req_level == 0:
        req_level = 3

    cand_level = 0
    for cand_deg in candidate_degrees:
        cand_lower = str(cand_deg).lower()
        for deg, lvl in DEGREE_LEVELS.items():
            if deg in cand_lower:
                cand_level = max(cand_level, lvl)

    if cand_level == 0:
        cand_level = 2 

    if cand_level >= req_level:
        return 1.0
    else:
        return max(0.5, cand_level / req_level)


def calculate_match(
    resume_text: str,
    job_skills,
    resume_skills: Optional[List[str]] = None,
    required_exp: int = 0,
    candidate_exp: int = 0,
    required_degree: Optional[str] = None,
    candidate_degrees: Optional[list] = None,
    required_certs: Optional[List[str]] = None,
    required_langs: Optional[List[str]] = None,
    weights: Optional[dict] = None
) -> Dict[str, Any]:
    """
    حساب الترتيب الشامل متعدد الأبعاد (Multi-Criteria Ranking) بدعم Explainable AI
    """
    
    # 1️⃣ استخراج وتجهيز البروفايل الدلالي
    cand_profile = build_semantic_profile(resume_text) if resume_text else {}
    cand_entities = cand_profile.get("entities", {})
    
    if not resume_skills and cand_entities:
        resume_skills = cand_entities.get("skills", [])
    elif not resume_skills:
        resume_skills = []

    # 2️⃣ معالجة المهارات المطلوبة للوظيفة
    if isinstance(job_skills, str):
        job_str = job_skills.strip()
        if ',' in job_str:
            req_skills_list = [s.strip().strip(string.punctuation) for s in job_str.split(',') if s.strip()]
        else:
            try:
                job_prof = build_semantic_profile(job_str)
                extracted = job_prof.get("entities", {}).get("skills", [])
                if extracted:
                    req_skills_list = [s for s in extracted]
                else:
                    clean_single = job_str.strip().strip(string.punctuation)
                    req_skills_list = [clean_single] if clean_single else []
            except Exception:
                clean_single = job_str.strip().strip(string.punctuation)
                req_skills_list = [clean_single] if clean_single else []
    elif isinstance(job_skills, list):
        req_skills_list = [str(s).strip().strip(string.punctuation) for s in job_skills if s]
    else:
        req_skills_list = []

    total_required = len(req_skills_list)

    # 3️⃣ توسيع مهارات المتقدم عبر Skill Graph
    expanded_resume_skills = []
    if resume_skills:
        if skill_graph_engine and hasattr(skill_graph_engine, 'expand_skills'):
            expanded_resume_skills = skill_graph_engine.expand_skills(resume_skills)
        else:
            expanded_resume_skills = resume_skills

    # 4️⃣ المطابقة المباشرة والدلالية للمهارات
    raw_req_skills = [s.strip() for s in req_skills_list if s]
    raw_cand_skills = [s.strip() for s in expanded_resume_skills if s]
    matched_skills_set = set()

    for req in raw_req_skills:
        req_norm = normalize_skill(req)
        matched = False
        
        # أ) مطابقة نصية
        for cand in raw_cand_skills:
            cand_norm = normalize_skill(cand)
            if req_norm == cand_norm or req_norm in cand_norm or cand_norm in req_norm:
                matched_skills_set.add(req)
                matched = True
                break
        
        # ب) مطابقة دلالية للمهارات
        if not matched and raw_cand_skills:
            try:
                req_vec = embedder.generate_embedding(req)
                for cand in raw_cand_skills:
                    cand_vec = embedder.generate_embedding(cand)
                    sim = util.cos_sim(req_vec, cand_vec).item()
                    if sim >= 0.65:
                        matched_skills_set.add(req)
                        break
            except Exception:
                pass

    matched_count = len(matched_skills_set)
    skills_ratio = round(matched_count / total_required, 4) if total_required > 0 else 1.0
    missing_skills_list = [s for s in raw_req_skills if s not in matched_skills_set]

    # 5️⃣ تقييم الخبرة
    cand_exp_val = candidate_exp if candidate_exp is not None and candidate_exp > 0 else cand_entities.get("experience_years", 0)
    if required_exp and required_exp > 0:
        exp_score = min(1.0, cand_exp_val / float(required_exp))
    else:
        exp_score = 1.0

    # 6️⃣ تقييم التعليم
    cand_degs = candidate_degrees if candidate_degrees is not None else cand_entities.get("degrees", [])
    edu_score = calculate_education_score(cand_degs, required_degree or "")

    # 7️⃣ تقييم الشهادات واللغات
    cand_certs = cand_entities.get("certifications", [])
    cand_langs = cand_entities.get("languages", [])
    cert_score = calculate_cert_score(cand_certs, required_certs or [])
    lang_score = calculate_lang_score(cand_langs, required_langs or [])

    # 8️⃣ التشابه الدلالي للنص الكامل (Semantic Score)
    cosine_sim = 0.0
    try:
        if resume_text and req_skills_list:
            job_text_rep = "Required skills and qualifications: " + ", ".join(req_skills_list)
            emb_cv = cand_profile.get("embeddings", {}).get("full_text", [])
            if not emb_cv:
                emb_cv = embedder.generate_embedding(resume_text)
            emb_job = embedder.generate_embedding(job_text_rep)
            
            if len(emb_cv) > 0 and len(emb_job) > 0:
                sim_tensor = util.cos_sim(emb_cv, emb_job)
                cosine_sim = max(0.0, min(1.0, float(sim_tensor.item())))
    except Exception:
        cosine_sim = skills_ratio

    # 9️⃣ تطبيق الأوزان المخصصة أو الافتراضية
    default_weights = {
        "skills": 0.35,
        "semantic": 0.20,
        "experience": 0.20,
        "education": 0.10,
        "certifications": 0.10,
        "languages": 0.05
    }
    
    applied_weights = weights if weights else default_weights

    # 🔟 حساب Final Rank الشامل
    w_skills = applied_weights.get("skills", 0.35)
    w_semantic = applied_weights.get("semantic", 0.20)
    w_exp = applied_weights.get("experience", 0.20)
    w_edu = applied_weights.get("education", 0.10)
    w_cert = applied_weights.get("certifications", 0.10)
    w_lang = applied_weights.get("languages", 0.05)

    skills_pts = round(skills_ratio * w_skills * 100, 2)
    semantic_pts = round(cosine_sim * w_semantic * 100, 2)
    exp_pts = round(exp_score * w_exp * 100, 2)
    edu_pts = round(edu_score * w_edu * 100, 2)
    cert_pts = round(cert_score * w_cert * 100, 2)
    lang_pts = round(lang_score * w_lang * 100, 2)

    final_rank = round(skills_pts + semantic_pts + exp_pts + edu_pts + cert_pts + lang_pts, 2)

    # 🌟 11) الشرح المتكامل لكلا الطرفين (Explainable AI Engine)
    matched_skills_list = list(matched_skills_set)
    
    match_status = "ممتاز" if final_rank >= 85 else ("جيد جداً" if final_rank >= 70 else "يحتاج تحسين")

    explainable_ai = {
        "recruiter_view": {
            "final_rank": final_rank,
            "score_contributions": {
                "skills_points": skills_pts,
                "experience_points": exp_pts,
                "semantic_points": semantic_pts,
                "education_points": edu_pts,
                "certification_points": cert_pts,
                "language_points": lang_pts
            },
            "skills_summary": {
                "matched": matched_skills_list,
                "missing": missing_skills_list
            }
        },
        "candidate_view": {
            "match_status": match_status,
            "compatibility_score": final_rank,
            "matched_skills": [f"✔️ {s}" for s in matched_skills_list],
            "skills_to_improve": [f"✖️ {s}" for s in missing_skills_list],
            "recommendation_text": (
                "ملفك الشخصي قوي جداً ومتوافق تماماً مع متطلبات الوظيفة!" if not missing_skills_list
                else f"لزيادة فرصك في هذه الوظيفة، ننصحك بكتساب أو إضافة المهارات التالية لملفك الشخصي: {', '.join(missing_skills_list)}."
            )
        }
    }

    return {
        'final_rank': final_rank,
        'breakdown': {
            'skills_score': round(skills_ratio * 100, 2),
            'semantic_score': round(cosine_sim * 100, 2),
            'experience_score': round(exp_score * 100, 2),
            'education_score': round(edu_score * 100, 2),
            'certification_score': round(cert_score * 100, 2),
            'language_score': round(lang_score * 100, 2)
        },
        'explainable_ai': explainable_ai,
        'matched_skills_count': matched_count,
        'total_required_skills': total_required,
        'candidate_exp_years': cand_exp_val,
        'required_exp_years': required_exp,
        'expanded_skills': expanded_resume_skills,
        'applied_weights': applied_weights
    }

# --- التوافقية مع النسخ القديمة ---
def match_profiles(candidate_text: str, job_description_text: str) -> dict:
    return calculate_match(
        resume_text=candidate_text,
        job_skills=job_description_text,
        resume_skills=[],
        required_exp=0,
        candidate_exp=0
    )

def calculate_cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    if vec1 is None or vec2 is None:
        return 0.0
    dot_product = np.dot(vec1, vec2)
    norm_a = np.linalg.norm(vec1)
    norm_b = np.linalg.norm(vec2)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(dot_product / (norm_a * norm_b))