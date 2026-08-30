"""
وحدة التدقيق (Fairness & Audit)
تفحص النتائج بحثاً عن أنماط غير منطقية وتقرر إن كانت الحالة بحاجة لمراجعة بشرية.
"""

def check_fairness(final_score: float, match_details: dict, threshold: float = 40.0) -> dict:
    """
    تفحص درجة التوافق والمقاييس المساعدة لتحديد إن كانت النتيجة "مشكوك فيها".
    
    المدخلات:
    - final_score: الدرجة النهائية (%)
    - match_details: القاموس الناتج من calculate_match
    - threshold: الحد الأدنى للدرجة قبل اعتبارها مشكوكاً فيها
    
    المخرجات:
    - flagged: هل الحالة مرفوعة للمراجعة؟
    - reason: سبب الرفع (إن وجد)
    """
    flagged = False
    reasons = []

    # ---- قاعدة 1: درجة منخفضة جداً ----
    if final_score < threshold:
        flagged = True
        reasons.append(f"الدرجة النهائية منخفضة جداً ({final_score}%) وقد يكون هناك مرشح كفء لم يتم تقييمه جيداً.")

    # ---- قاعدة 2: تطابق كامل مشبوه ----
    if final_score == 100.0:
        flagged = True
        reasons.append("الدرجة 100% وهي حالة نادرة قد تدل على تطابق غير طبيعي، يفضل المراجعة.")

    # ---- قاعدة 3: مهارات متطابقة تماماً ولكن كلمات مفتاحية ضعيفة ----
    skills_ratio = match_details.get('skills_match_ratio', 0)
    cosine_sim = match_details.get('cosine_similarity', 0)
    if skills_ratio > 0.9 and cosine_sim < 0.2:
        flagged = True
        reasons.append("تطابق عالٍ جداً في المهارات ولكن ضعيف في السياق العام، قد يكون هناك حشو كلمات مفتاحية.")
    # إرجاع النتيجة بصيغة موحدة في كل الحالات
    return {
        'flagged': flagged,
        'reason': " | ".join(reasons) if reasons else ""
    }