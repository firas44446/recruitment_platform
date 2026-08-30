"""
محرك البحث والفلترة السريعة للمتجهات باستخدام FAISS
"""

import faiss
import numpy as np
from typing import List, Dict, Any, Optional
from srie.embedder import embedder

class FAISSVectorStore:
    def __init__(self, dimension: int = 384):
        """
        تهيئة فهرس FAISS
        dimension: 384 تعادل أبعاد متجهات نموذج all-MiniLM-L6-v2
        """
        self.dimension = dimension
        # استخدام IndexFlatIP للـ Inner Product (يساوي Cosine Similarity عند التطبيع L2)
        self.index = faiss.IndexFlatIP(self.dimension)
        # مصفوفة لتخزين معرفات المرشحين وبياناتهم المرجعية
        self.candidate_metadata: List[Dict[str, Any]] = []

    def add_candidate(self, candidate_id: Any, candidate_name: str, resume_text: str, embedding: List[float]):
        """
        إضافة سيرة ذاتية ومتجهها الدلالي إلى فهرس FAISS
        """
        if not embedding or len(embedding) != self.dimension:
            # توليد المتجه إن لم يكن ممرراً
            embedding = embedder.generate_embedding(resume_text).tolist()

        if len(embedding) == self.dimension:
            vec = np.array([embedding], dtype=np.float32)
            # تطبيع المتجه لحساب Cosine Similarity بشكل صحيح
            faiss.normalize_L2(vec)
            
            self.index.add(vec)
            self.candidate_metadata.append({
                "candidate_id": candidate_id,
                "candidate_name": candidate_name,
                "resume_text": resume_text
            })

    def search_top_candidates(self, query_text: str, top_k: int = 50) -> List[Dict[str, Any]]:
        """
        البحث السريع عن أفضل top_k مرشحين متطابقين دلالياً مع الوصف الوظيفي
        """
        if self.index.ntotal == 0:
            return []

        # توليد وتطبيع متجه الاستعلام (الوصف الوظيفي)
        query_vec = embedder.generate_embedding(query_text)
        if len(query_vec) == 0:
            return []

        query_vec = np.array([query_vec], dtype=np.float32)
        faiss.normalize_L2(query_vec)

        # تحديد عدد النتائج الفعلية المتاحة
        actual_k = min(top_k, self.index.ntotal)
        
        # البحث الفعلي في FAISS
        similarities, indices = self.index.search(query_vec, actual_k)

        results = []
        for sim, idx in zip(similarities[0], indices[0]):
            if idx != -1 and idx < len(self.candidate_metadata):
                meta = self.candidate_metadata[idx].copy()
                meta["faiss_semantic_score"] = round(float(sim) * 100, 2)
                results.append(meta)

        return results

    def clear(self):
        """تفريغ الفهرس إعادة التهيئة"""
        self.index.reset()
        self.candidate_metadata = []

# كائن أحادي (Singleton Instance) للاستخدام المباشر عبر التطبيق
vector_store = FAISSVectorStore()