"""
srie/extractor.py
وحدة استخراج الكيانات المتقدمة (Advanced NER & Skill Extractor)
تجمع بين الاستخراج السياقي والمرن، التحليل النحوي (spaCy/Camel Tools)،
التضمين الدلالي (SBERT KB Matching)، مع دعم كامل للغتين العربية والإنجليزية.
"""

import json
import re
import string
from typing import List, Set, Tuple, Optional, Dict, Any

import spacy
from sentence_transformers import SentenceTransformer, util

# متغيرات عامة محفزة في الذاكرة
_nlp_en = None
_nlp_ar = None
_sbert_model = None
_skills_en = None
_skills_ar = None
_skills_en_emb = None
_skills_ar_emb = None
_sbert_model_name = 'paraphrase-MiniLM-L6-v2'
_MIN_SEMANTIC_THRESHOLD = 0.70
_DISCOVERY_THRESHOLD = 0.60


def _load_models():
    global _nlp_en, _nlp_ar, _sbert_model, _skills_en, _skills_ar, _skills_en_emb, _skills_ar_emb

    if _sbert_model is None:
        try:
            _sbert_model = SentenceTransformer(_sbert_model_name)
        except Exception:
            _sbert_model = SentenceTransformer('paraphrase-MiniLM-L6-v2')

    if _nlp_en is None:
        try:
            _nlp_en = spacy.load("en_core_web_lg")
        except Exception:
            _nlp_en = spacy.load("en_core_web_sm")

        try:
            with open('data/skills_kb_en.json', 'r', encoding='utf-8') as f:
                _skills_en = json.load(f)
        except Exception:
            _skills_en = ["python", "fastapi", "postgresql", "sql", "machine learning", "deep learning", "data science"]

        if "entity_ruler" not in _nlp_en.pipe_names:
            ruler = _nlp_en.add_pipe("entity_ruler", before="ner")
            ruler.add_patterns([{"label": "SKILL", "pattern": s} for s in _skills_en])

        if _skills_en and _sbert_model is not None:
            _skills_en_emb = _sbert_model.encode(_skills_en, convert_to_tensor=True)

    if _nlp_ar is None:
        try:
            from camel_tools.tokenizers.word import simple_word_tokenize
            _nlp_ar = {'tokenizer': simple_word_tokenize}
        except Exception:
            _nlp_ar = {'tokenizer': lambda t: t.split()}

        try:
            with open('data/skills_kb_ar.json', 'r', encoding='utf-8') as f:
                _skills_ar = json.load(f)
        except Exception:
            _skills_ar = ["بايثون", "قواعد بيانات", "تعلم الآلة", "ذكاء اصطناعي"]

        if _skills_ar and _sbert_model is not None:
            _skills_ar_emb = _sbert_model.encode(_skills_ar, convert_to_tensor=True)


def extract_skills_flexibly(clean_text: str, custom_job_skills: Optional[List[str]] = None) -> List[str]:
    if not clean_text:
        return []

    found_skills = set()
    text_clean = clean_text.strip().strip(string.punctuation)

    # 🟢 إذا كان النص المدخل عبارة عن كلمة واحدة أو كلمتين فقط، نعتبره المهارة نفسها مباشرة!
    if len(text_clean.split()) <= 2 and not any(char.isdigit() for char in text_clean):
        return [text_clean]
    
    # ... باقي كود الدالة كما هو
    

    # 🟢 A. المطابقة المباشرة مع قاموس المهارات الأساسي (Direct Keyword Scan)
    # نضمن فحص القائمة المعرفة في _skills_en بغض النظر عن سياق الجملة
    global _skills_en
    skills_to_check = _skills_en if _skills_en else ["python", "fastapi", "postgresql", "sql", "docker"]
    
    for sk in skills_to_check:
        pattern = r'\b' + re.escape(sk.lower()) + r'\b'
        if re.search(pattern, text_clean.lower()):
            # إعادة الصياغة بالشكل المناسب (مثلاً FastAPI)
            found_skills.add("FastAPI" if sk.lower() == "fastapi" else sk.title())

    # 🟢 B. مطابقة مهارات الوظيفة المطلوبة ديناميكياً داخل نص السيرة الذاتية
    if custom_job_skills:
        for skill in custom_job_skills:
            if isinstance(skill, str) and skill.strip():
                clean_sk = skill.strip().strip(string.punctuation).lower()
                pattern = r'\b' + re.escape(clean_sk) + r'\b'
                if re.search(pattern, text_clean.lower()):
                    found_skills.add(skill.strip())

    # 🟢 C. الاستخراج السياقي القائم على الأنماط والعناوين
    patterns = [
        r'(?:skills|technologies|tools|languages|frameworks|tech stack)\s*[:\-–]\s*([^\n\.]+)',
        r'(?:المهارات|التقنيات|الأدوات|اللغات البرمجية|خبرات تقنية)\s*[:\-–]\s*([^\n\.]+)'
    ]

    for pat in patterns:
        matches = re.findall(pat, clean_text, re.IGNORECASE)
        for match in matches:
            tokens = [t.strip().strip(string.punctuation) for t in re.split(r'[,|/•\t]', match) if t.strip()]
            for token in tokens:
                if 2 <= len(token) <= 30 and not token.isnumeric():
                    found_skills.add(token)

    return list(found_skills)


def extract_experience_years(text: str) -> int:
    """استخراج عدد سنوات الخبرة من النص بواسطة Regex باللغتين"""
    if not text:
        return 0
    patterns = [
        r'(\d+)\s*\+?\s*(?:years?|yrs?|سنوات|سنة|عام|أعوام)',
        r'(?:خبرة|experience)\s*(?:of|من)?\s*(\d+)'
    ]
    found_years = []
    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            try:
                val = int(match) if isinstance(match, str) else int(match[0])
                if val < 50:  # استبعاد الأرقام الغريبة أو التواريخ
                    found_years.append(val)
            except (ValueError, IndexError):
                pass
    return max(found_years) if found_years else 0


def _is_candidate_text(text: str) -> bool:
    cand = text.strip()
    if len(cand) < 3:
        return False
    if all(ch in string.punctuation + string.digits for ch in cand):
        return False
    lower = cand.lower()
    if lower in {
        'and', 'or', 'the', 'for', 'with', 'in', 'on', 'of', 'to', 'from',
        'by', 'using', 'skills', 'experience', 'work', 'years', 'year'
    }:
        return False
    return True


def _extract_candidates_en(doc) -> List[str]:
    candidates = set()
    for chunk in doc.noun_chunks:
        cand = chunk.text.strip()
        if _is_candidate_text(cand):
            candidates.add(cand)
    tokens = [t.text for t in doc if not t.is_punct]
    for n in range(1, 5):
        for i in range(len(tokens) - n + 1):
            cand = ' '.join(tokens[i:i+n]).strip()
            if _is_candidate_text(cand):
                candidates.add(cand)
    return list(candidates)


def _generate_ar_candidates(tokens: List[str], max_n: int = 4) -> List[str]:
    candidates = set()
    for n in range(1, max_n + 1):
        for i in range(len(tokens) - n + 1):
            cand = ' '.join(tokens[i:i+n]).strip()
            if _is_candidate_text(cand):
                candidates.add(cand)
    return list(candidates)


def _match_candidates_to_kb(candidates: List[str], skills: List[str], skills_emb, threshold: float, discovery_threshold: float) -> Tuple[Set[str], Set[str]]:
    semantic_matches = set()
    discovered_candidates = set()
    if not candidates or not skills or skills_emb is None or _sbert_model is None:
        return semantic_matches, discovered_candidates

    try:
        cand_emb = _sbert_model.encode(candidates, convert_to_tensor=True)
        cos_sim = util.cos_sim(cand_emb, skills_emb)
        for idx, candidate in enumerate(candidates):
            sim_row = cos_sim[idx]
            top_idx = int(sim_row.argmax())
            top_score = float(sim_row[top_idx])
            if top_score >= threshold:
                semantic_matches.add(skills[top_idx])
            elif top_score >= discovery_threshold:
                discovered_candidates.add(candidate)
    except Exception:
        pass

    return semantic_matches, discovered_candidates


def extract_entities_en(clean_text: str, custom_job_skills: Optional[List[str]] = None) -> dict:
    _load_models()
    doc = _nlp_en(clean_text)

    # 1️⃣ استخراج الكيانات الأساسية عبر spaCy
    skills_ruler = set([ent.text.strip() for ent in doc.ents if ent.label_ == "SKILL"])
    orgs = list(set([ent.text.strip() for ent in doc.ents if ent.label_ == "ORG"]))
    degrees = list(set([ent.text.strip() for ent in doc.ents if ent.label_ == "DEGREE"]))

    # 2️⃣ استخراج المرشحات والمطابقة الدلالية عبر SBERT
    candidates = _extract_candidates_en(doc)
    semantic_matches, suggested_skills = _match_candidates_to_kb(
        candidates,
        _skills_en or [],
        _skills_en_emb,
        _MIN_SEMANTIC_THRESHOLD,
        _DISCOVERY_THRESHOLD
    )

    # 3️⃣ الاستخراج المرن والمباشر للكلمات المفتاحية (Dynamic & Flexible Skills)
    flexible_skills = extract_skills_flexibly(clean_text, custom_job_skills)

    # 4️⃣ دمج كافة المصادر وتنظيف التكرار مع الحفاظ على تنسيق الأسماء
    raw_all_skills = set(skills_ruler) | set(semantic_matches) | set(flexible_skills)
    
    # معالجة توحيد حالة الأحرف لعدم تكرار المهارة بأشكال مختلفة (مثلاً FastAPI بدلاً من fastapi)
    final_skills = set()
    for sk in raw_all_skills:
        if not sk or not isinstance(sk, str):
            continue
        sk_clean = sk.strip()
        # تصحيح الشكل الجمالي للمهارات الشهيرة
        if sk_clean.lower() == "fastapi":
            final_skills.add("FastAPI")
        elif sk_clean.lower() == "postgresql":
            final_skills.add("PostgreSQL")
        else:
            final_skills.add(sk_clean)

    experience_years = extract_experience_years(clean_text)
    certifications = extract_certifications(clean_text)
    languages = extract_languages(clean_text)

    return {
        'skills': list(final_skills),
        'suggested_skills': sorted(list(suggested_skills)),
        'organizations': orgs,
        'degrees': degrees,
        'certifications': certifications,
        'languages': languages,
        'experience_years': experience_years
    }

def extract_entities_ar(clean_text: str, custom_job_skills: Optional[List[str]] = None) -> dict:
    _load_models()
    tokenizer = _nlp_ar['tokenizer']
    tokens = tokenizer(clean_text)

    skills_ar_kb = _skills_ar if _skills_ar is not None else []
    lower_text = clean_text.lower()
    skills_kb_matches = [skill for skill in skills_ar_kb if skill.lower() in lower_text]

    candidates = _generate_ar_candidates(tokens, max_n=4)
    semantic_matches, suggested_skills = _match_candidates_to_kb(
        candidates,
        _skills_ar or [],
        _skills_ar_emb,
        _MIN_SEMANTIC_THRESHOLD,
        _DISCOVERY_THRESHOLD
    )

    flexible_skills = extract_skills_flexibly(clean_text, custom_job_skills)
    all_skills = list(set(skills_kb_matches) | semantic_matches | set(flexible_skills))
    experience_years = extract_experience_years(clean_text)

    return {
        'skills': all_skills,
        'suggested_skills': sorted(list(suggested_skills)),
        'organizations': [],
        'degrees': [],
        'experience_years': experience_years
    }


def extract_entities(clean_text: str, lang: str = 'en', custom_job_skills: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    الدالة الرئيسية للاستخراج الشامل
    """
    if lang == 'ar':
        return extract_entities_ar(clean_text, custom_job_skills=custom_job_skills)
    else:
        return extract_entities_en(clean_text, custom_job_skills=custom_job_skills)

#  دالة استخراج الشهادات الاحترافية (Certifications Extractor)
KNOWN_CERTS = [
    "pmp", "aws certified", "aws", "azure", "cissp", "ccna", "ccnp", 
    "ceh", "scrum master", "csm", "comptia", "google cloud", "tfug"
]

def extract_certifications(clean_text: str) -> List[str]:
    if not clean_text:
        return []
    text_lower = clean_text.lower()
    found_certs = set()
    
    for cert in KNOWN_CERTS:
        pattern = r'\b' + re.escape(cert) + r'\b'
        if re.search(pattern, text_lower):
            found_certs.add(cert.upper() if len(cert) <= 4 else cert.title())
            
    return list(found_certs)


#  دالة استخراج اللغات (Languages Extractor)
KNOWN_LANGUAGES = ["arabic", "english", "french", "german", "spanish", "chinese", "العربية", "الإنجليزية", "الفرنسية"]

def extract_languages(clean_text: str) -> List[str]:
    if not clean_text:
        return []
    text_lower = clean_text.lower()
    found_langs = set()
    
    for lang in KNOWN_LANGUAGES:
        pattern = r'\b' + re.escape(lang) + r'\b'
        if re.search(pattern, text_lower):
            found_langs.add(lang.capitalize())
            
    return list(found_langs)    