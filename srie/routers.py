"""
routers/srie.py
راوتر خدمات SRIE (Semantic Matcher & Profile Building)
"""

"""from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from srie.representation import build_semantic_profile
from srie.matcher import calculate_match
from srie.reranker import reranker
from typing import List, Dict, Any

router = APIRouter(
    prefix="/srie",
    tags=["محرك التحليل والمطابقة (SRIE Engine)"]
)

class MatchRequest(BaseModel):
    candidate_text: str
    job_description_text: str

class TextExtractRequest(BaseModel):
    text: str


class RerankRequest(BaseModel):
    job_description: str
    candidates: List[Dict[str, Any]]  # قائمة المرشحين مع بياناتهم (مثل السيرة الذاتية، المهارات الموسعة، إلخ)

@router.post("/extract-text")
""" """def extract_text_endpoint(payload: TextExtractRequest):
    
    if not payload.text.strip():
        raise HTTPException(status_code=400, detail="النص المدخل فارغ!")
    
    profile = build_semantic_profile(payload.text)
    return {
        "success": True,
        "profile": profile
    }

@router.post("/match")
def match_cv_with_job(payload: MatchRequest):
    if not payload.candidate_text.strip() or not payload.job_description_text.strip():
        raise HTTPException(status_code=400, detail="يجب توفير السيرة الذاتية والوصف الوظيفي!")
    
    match_result = calculate_match(
        resume_text=payload.candidate_text,
        job_skills=payload.job_description_text
    )
    return {
        "success": True,
        "result": match_result
    }

@router.post("/rerank")
def rerank_candidates(payload: RerankRequest):
    if not payload.job_description.strip() or not payload.candidates:
        raise HTTPException(status_code=400, detail="يجب توفير الوصف الوظيفي وقائمة المرشحين!")
    
    reranked_list = reranker.rerank(payload.job_description, payload.candidates)
    return {
        "success": True,
        "count": len(reranked_list),
        "results": reranked_list
    } 
"""