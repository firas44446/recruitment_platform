"""
srie/reranker.py
وحدة إعادة الترتيب الدقيق باستخدام Cross-Encoder
"""

from sentence_transformers import CrossEncoder
from typing import List, Dict, Any

class RerankerService:
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(RerankerService, cls).__new__(cls)
            cls._instance._init_model()
        return cls._instance

    def _init_model(self):
        try:
            # نموذج ممتاز وسريع جداً مخصص للـ Re-ranking
            print("[SRIE Reranker] Loading Cross-Encoder model...")
            self._model = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
            print("[SRIE Reranker] Model loaded successfully!")
        except Exception as e:
            print(f"[SRIE Reranker Error] Failed to load model: {e}")
            self._model = None

    def rerank(self, job_description: str, candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        تقبل الوصف الوظيفي وقائمة بأفضل المرشحين وتُعيد ترتيبهم
        """
        if not self._model or not candidates or not job_description:
            return candidates

        # 1. تجهيز الأزواج للمقارنة المباشرة: (الوصف الوظيفي, نص السيرة الذاتية)
        pairs = []
        for cand in candidates:
            # نأخذ النص الخام أو ملخص الكيانات المتاحة
            cv_text = cand.get('resume_text', '') or str(cand.get('expanded_skills', ''))
            pairs.append((job_description, cv_text))

        try:
            # 2. حساب درجات التوافق الدقيقة من Cross-Encoder
            raw_scores = self._model.predict(pairs)

            # 3. دمج الدرجة الجديدة مع بيانات كل مرشح
            for idx, score in enumerate(raw_scores):
                # تحويل الدرجة لنظام مئوي موحد (0 - 100)
                # ms-marco يعطي درجات Sigmoid/Logits؛ نقوم بتطبيعها
                normalized_score = float(1 / (1 + pow(2.71828, -score))) * 100.0
                candidates[idx]['rerank_score'] = round(normalized_score, 2)

            # 4. إعادة ترتيب المرشحين تنازلياً حسب درجة Cross-Encoder
            sorted_candidates = sorted(
                candidates, 
                key=lambda x: x.get('rerank_score', 0), 
                reverse=True
            )
            return sorted_candidates

        except Exception as e:
            print(f"[SRIE Reranker Exception] Error during prediction: {e}")
            return candidates

# كائن عام جاهز للاستخدام
reranker = RerankerService()