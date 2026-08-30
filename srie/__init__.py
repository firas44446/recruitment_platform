"""
Semantic Recruitment Intelligence Engine (SRIE) Package
======================================================
وحدة الذكاء الاصطناعي والمطابقة الدلالية للسير الذاتية.
"""

from .config import CURRENT_ENGINE
from .parser import extract_text_from_file
from .cleaner import clean_and_extract_metadata
from .lang_detector import detect_language
from .normalizer import normalize_text, normalize_arabic
from .embedder import embedder
from .representation import build_semantic_profile
from .extractor import extract_entities
from .matcher import match_profiles, calculate_cosine_similarity, calculate_match
from .skill_graph import skill_graph_engine


__all__ = [
    "CURRENT_ENGINE",
    "extract_text_from_file",
    "clean_and_extract_metadata",
    "detect_language",
    "normalize_text",
    "normalize_arabic",
    "embedder",
    "build_semantic_profile",
    "extract_entities",
    "match_profiles",
    "calculate_cosine_similarity",
    "calculate_match",
    "skill_graph_engine"
]