"""
راوتر محرك التحليل والمطابقة الذكي (SRIE Engine Router)
مربوط بمحرك البحث السريع FAISS وطبقة Explainable AI
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from srie.representation import build_semantic_profile
from srie.matcher import calculate_match
from srie.reranker import reranker
from srie.vector_store import vector_store

router = APIRouter(
    prefix="/srie",
    tags=["محرك التحليل والمطابقة (SRIE Engine)"]
)

# 1️⃣ نماذج البيانات (Pydantic Schemas)

class TextExtractRequest(BaseModel):
    text: str

class MatchRequest(BaseModel):
    resume_text: str
    job_skills: Any
    required_exp: Optional[int] = 0
    candidate_exp: Optional[int] = 0
    required_degree: Optional[str] = None
    candidate_degrees: Optional[List[str]] = None
    required_certs: Optional[List[str]] = None
    required_langs: Optional[List[str]] = None
    weights: Optional[Dict[str, float]] = None

class CandidateItem(BaseModel):
    candidate_id: Optional[Any] = None
    candidate_name: Optional[str] = "Candidate"
    resume_text: str

class RerankRequest(BaseModel):
    job_description: str
    top_candidates: List[CandidateItem]

class IndexCandidateRequest(BaseModel):
    candidate_id: Any
    candidate_name: str
    resume_text: str

class FastSearchRankRequest(BaseModel):
    job_description_text: str
    job_skills: Any
    top_k: Optional[int] = 50
    required_exp: Optional[int] = 0
    required_degree: Optional[str] = None
    required_certs: Optional[List[str]] = None
    required_langs: Optional[List[str]] = None
    weights: Optional[Dict[str, float]] = None


# 2️⃣ نقاط النهاية (API Endpoints)

# أ) استخراج النص والبروفايل الدلالي
@router.post("/extract-text")
def extract_text_endpoint(payload: TextExtractRequest):
    if not payload.text.strip():
        raise HTTPException(status_code=400, detail="النص المدخل فارغ!")
    
    profile = build_semantic_profile(payload.text)
    profile.pop("embeddings", None)
    
    return {
        "success": True,
        "profile": profile
    }

# ب) المطابقة الفردية المباشرة مع الشرح (Individual Matching + XAI)
@router.post("/match")
def match_cv_with_job(payload: MatchRequest):
    if not payload.resume_text or not payload.resume_text.strip():
        raise HTTPException(status_code=400, detail="يجب توفير النص الخاص بالسيرة الذاتية!")
    
    try:
        result = calculate_match(
            resume_text=payload.resume_text,
            job_skills=payload.job_skills,
            required_exp=payload.required_exp,
            candidate_exp=payload.candidate_exp,
            required_degree=payload.required_degree,
            candidate_degrees=payload.candidate_degrees,
            required_certs=payload.required_certs,
            required_langs=payload.required_langs,
            weights=payload.weights
        )
        return {
            "success": True,
            "result": result
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal Engine Error: {str(e)}")

# ج) إدراج مرشح في فهرس FAISS للبحث السريع
@router.post("/index-candidate")
def index_candidate_endpoint(payload: IndexCandidateRequest):
    vector_store.add_candidate(
        candidate_id=payload.candidate_id,
        candidate_name=payload.candidate_name,
        resume_text=payload.resume_text,
        embedding=[]
    )
    return {
        "success": True,
        "message": f"تمت إضافة المرشح {payload.candidate_name} للفهرس بنجاح",
        "total_indexed": vector_store.index.ntotal
    }

# د) البحث والترتيب الفائق المربوط بـ FAISS و Explainable AI
@router.post("/fast-search-rank")
def fast_search_rank_endpoint(payload: FastSearchRankRequest):
    if vector_store.index.ntotal == 0:
        raise HTTPException(status_code=400, detail="فهرس FAISS فارغ! يرجى إدراج سير ذاتية أولاً عبر /index-candidate.")

    # 1. الاسترجاع السريع عبر المتجهات (FAISS Vector Search)
    top_candidates = vector_store.search_top_candidates(
        query_text=payload.job_description_text,
        top_k=payload.top_k
    )

    # 2. حساب المطابقة الشاملة والـ Explainable AI لكل مرشح مسترجع
    ranked_results = []
    for cand in top_candidates:
        match_info = calculate_match(
            resume_text=cand["resume_text"],
            job_skills=payload.job_skills,
            required_exp=payload.required_exp,
            required_degree=payload.required_degree,
            required_certs=payload.required_certs,
            required_langs=payload.required_langs,
            weights=payload.weights
        )
        
        ranked_results.append({
            "candidate_id": cand["candidate_id"],
            "candidate_name": cand["candidate_name"],
            "faiss_speed_retrieval_score": cand["faiss_semantic_score"],
            "final_rank": match_info["final_rank"],
            "breakdown": match_info["breakdown"],
            "explainable_ai": match_info["explainable_ai"],  # 🌟 تضمين تقرير الشرح المزدوج
            "matched_skills_count": match_info["matched_skills_count"],
            "total_required_skills": match_info["total_required_skills"]
        })

    # 3. إعادة الترتيب تنازلياً حسب final_rank
    ranked_results.sort(key=lambda x: x["final_rank"], reverse=True)

    return {
        "success": True,
        "retrieved_count": len(ranked_results),
        "total_in_index": vector_store.index.ntotal,
        "results": ranked_results
    }

# هـ) إعادة الترتيب الدلالي المتقدم (Reranker)
@router.post("/rerank")
def rerank_candidates_endpoint(payload: RerankRequest):
    if not payload.job_description.strip() or not payload.top_candidates:
        raise HTTPException(status_code=400, detail="يجب توفير الوصف الوظيفي وقائمة المرشحين!")

    candidates_list = [cand.dict() for cand in payload.top_candidates]
    reranked_list = reranker.rerank(payload.job_description, candidates_list)
    
    return {
        "success": True,
        "count": len(reranked_list),
        "results": reranked_list
    }