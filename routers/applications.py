"""
راوتر التقديمات (Applications Router)
يتعامل مع تقديم المتقدمين، جلب الطلبات لمسؤول التوظيف، جدولة المقابلات، والتوصيات.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from pydantic import BaseModel
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import Application, Job, Resume, User
from srie.parser import extract_text_from_file
from srie.cleaner import clean_and_extract_metadata
from srie.extractor import extract_entities
from srie.matcher import calculate_match
from srie.auditor import check_fairness
from srie.reranker import reranker  # استيراد الـ Reranker لإعادة ترتيب المرشحين
import json, os
from fastapi.responses import FileResponse

router = APIRouter(prefix="/applications", tags=["التقديمات"])

# ================= 1️⃣ تقديم السيرة الذاتية (للمتقدمين) =================
@router.post("/apply")
async def apply(
    background_tasks: BackgroundTasks,
    job_id: int = Form(...),
    user_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    job = db.query(Job).filter(Job.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="الوظيفة غير موجودة.")

    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    full_file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(full_file_path, "wb") as f:
        f.write(await file.read())

    # 1. إنشاء السيرة والطلب الأولي فوراً بحالة مبدئية
    resume = Resume(
        user_id=user_id,
        file_path=full_file_path,
        parsed_data={}
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)

    application = Application(
        user_id=user_id,
        job_id=job_id,
        resume_id=resume.resume_id,
        match_score=0.0,
        score_breakdown={},
        flagged=False,
        flag_reason="قيد التحليل والتسجيل بواسطة الـ AI"
    )
    db.add(application)
    db.commit()
    db.refresh(application)

    # 2. إرسال جميع العمليات المعقدة لتُنفذ في الخلفية
    from backend.database import SessionLocal
    background_tasks.add_task(
        process_application_ai_in_background,
        application.application_id,
        resume.resume_id,
        full_file_path,
        job_id,
        user_id,
        SessionLocal
    )

    # 3. إرجاع الرد الفوري للواجهة بسرعة فائقة
    return {
        "message": "تم التقديم بنجاح! يتم الآن تحليل وتدقيق السيرة الذاتية بواسطة الذكاء الاصطناعي.",
        "application_id": application.application_id,
        "match_score": 0.0,
        "flagged": False
    }


# ================= 2️⃣ مسار لوحة الـ HR: جلب المتقدمين مرتبين =================
@router.get("/hr/list")
def get_hr_applications(job_id: Optional[int] = None, db: Session = Depends(get_db)):
    """جلب الطلبات المرفوعة لمسؤول التوظيف مع التفاصيل والترتيب"""
    query = db.query(Application)
    if job_id:
        query = query.filter(Application.job_id == job_id)
    
    apps = query.order_by(Application.match_score.desc()).all()
    results = []
    
    for app in apps:
        user = db.query(User).filter(User.user_id == app.user_id).first()
        job = db.query(Job).filter(Job.job_id == app.job_id).first()
        resume = db.query(Resume).filter(Resume.resume_id == app.resume_id).first()
        
        # 🧠 تمرير تفاصيل المطابقة المحفوظة من محرك SRIE إلى لوحة HR.
        stored_match = app.score_breakdown if isinstance(app.score_breakdown, dict) else {}

        results.append({
            "application_id": app.application_id,
            "applicant_name": user.full_name if user else "غير معروف",
            "applicant_email": user.email if user else "-",
            "job_title": job.title if job else "وظيفة محذوفة",
            "match_score": app.match_score or 0.0,
            "status": app.status or "قيد المراجعة",
            "flagged": app.flagged,
            "flag_reason": app.flag_reason,
            "resume_path": resume.file_path if resume else None,
            "applied_at": str(app.created_at) if hasattr(app, "created_at") else "",

            # 🌟 Explainable AI
            "breakdown": stored_match.get("breakdown", {}),
            "explainable_ai": stored_match.get("explainable_ai", {}),
            "applied_weights": stored_match.get("applied_weights", {}),
            "matched_skills_count": stored_match.get("matched_skills_count", 0),
            "total_required_skills": stored_match.get("total_required_skills", 0),
            "candidate_exp_years": stored_match.get("candidate_exp_years", 0),
            "required_exp_years": stored_match.get("required_exp_years", 0),
            "expanded_skills": stored_match.get("expanded_skills", [])
        })
    return results


# ================= 3️⃣ مسار لوحة الـ HR: الحالات المعلقة للمراجعة =================
@router.get("/flagged")
def get_flagged_applications(job_id: Optional[int] = None, company_id: Optional[int] = None, db: Session = Depends(get_db)):
    """
    جلب كافة الطلبات المرفوعة للمراجعة مع التفسيرات وتفاصيل المطابقة
    """
    query = db.query(Application).filter(Application.flagged == True)
    if job_id:
        query = query.filter(Application.job_id == job_id)
        
    apps = query.all()
    
    results = []
    for app in apps:
        score_bd = app.score_breakdown or {}
        if isinstance(score_bd, str):
            try:
                score_bd = json.loads(score_bd)
            except Exception:
                score_bd = {}

        breakdown_data = score_bd.get("breakdown", score_bd)
        explainable_data = score_bd.get("explainable_ai", getattr(app, "explainable_ai", {}))
        
        if isinstance(explainable_data, str):
            try:
                explainable_data = json.loads(explainable_data)
            except Exception:
                explainable_data = {}

        candidate_name = app.user.full_name if (app.user and app.user.full_name) else "مرشح"
        job_title = app.job.title if app.job else "غير محدد"

        results.append({
            "application_id": app.application_id,
            "id": app.application_id,
            "job_id": app.job_id,
            "job_title": job_title,
            "candidate_name": candidate_name,
            "applicant_name": candidate_name,
            "candidate_email": app.user.email if app.user else "",
            "match_score": app.match_score if app.match_score is not None else 0.0,
            "flag_reason": app.flag_reason or "مرفوع للمراجعة البشرية",
            "score_breakdown": score_bd,
            "breakdown": breakdown_data,
            "explainable_ai": explainable_data,
            "cv_download_url": f"/applications/{app.application_id}/download-cv",
            "created_at": str(app.created_at) if hasattr(app, "created_at") else ""
        })
        
    return {"success": True, "count": len(results), "data": results}


# ================= 4️⃣ مسار تحديث حالة الطلب (قبول/رفض) =================
class StatusUpdate(BaseModel):
    status: str

@router.put("/{app_id}/status")
def update_application_status(app_id: int, status_data: StatusUpdate, db: Session = Depends(get_db)):
    application = db.query(Application).filter(Application.application_id == app_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="طلب التقديم هذا غير موجود.")
    application.status = status_data.status
    db.commit()
    return {"message": "تم تحديث حالة الطلب بنجاح", "new_status": application.status}


# ================= 5️⃣ مسار جدولة المقابلة =================
@router.post("/schedule-interview")
def schedule_interview(
    application_id: int = Form(...),
    interview_type: str = Form(...),
    interview_date: str = Form(...),
    interview_time: str = Form(...),
    location_or_link: str = Form(...),
    db: Session = Depends(get_db)
):
    app = db.query(Application).filter(Application.application_id == application_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="الطلب غير موجود")
    
    app.status = "مقابلة مجدولة"
    app.flag_reason = f"مقابلة {interview_type} بتاريخ {interview_date} الساعة {interview_time} ({location_or_link})"
    db.commit()
    return {"message": "تم جدولة المقابلة بنجاح"}


# ================= 6️⃣ مسار التوصيات المهنية مع Explainable AI =================

@router.get("/recommendations/{user_id}")
def get_recommendations(user_id: int, db: Session = Depends(get_db)):

    applications = (
        db.query(Application)
        .filter(Application.user_id == user_id)
        .all()
    )

    if not applications:
        return {
            "recommendations": [],
            "general_recommendations": [
                "قدم سيرتك الذاتية أولاً للحصول على توصيات مهنية مخصصة.",
                "اختر وظيفة من قسم الوظائف المتاحة ثم ارفع السيرة الذاتية للتقييم.",
            ]
        }

    recommendations = []

    for app in applications:

        # =========================
        # 1. جلب بيانات الوظيفة والسيرة
        # =========================

        job = (
            db.query(Job)
            .filter(Job.job_id == app.job_id)
            .first()
        )

        resume = (
            db.query(Resume)
            .filter(Resume.resume_id == app.resume_id)
            .first()
        )

        if not job or not resume:
            continue

        # =========================
        # 2. استخراج نتيجة التحليل المحفوظة
        # =========================

        stored_match = (
            app.score_breakdown
            if isinstance(app.score_breakdown, dict)
            else {}
        )

        # =========================
        # 3. Explainable AI
        # =========================

        xai_data = stored_match.get(
            "explainable_ai",
            {}
        )

        # =========================
        # 4. استخراج Breakdown
        # =========================

        stored_breakdown = stored_match.get("breakdown")

        if not isinstance(stored_breakdown, dict):
            # دعم الحالة التي يكون فيها breakdown محفوظاً مباشرة
            # داخل score_breakdown
            stored_breakdown = stored_match

        breakdown = {
            "skills_points": stored_breakdown.get(
                "skills_points",
                stored_breakdown.get("skills_score", 0)
            ),

            "semantic_points": stored_breakdown.get(
                "semantic_points",
                stored_breakdown.get("semantic_score", 0)
            ),

            "experience_points": stored_breakdown.get(
                "experience_points",
                stored_breakdown.get("experience_score", 0)
            ),

            "education_points": stored_breakdown.get(
                "education_points",
                stored_breakdown.get("education_score", 0)
            ),

            "certification_points": stored_breakdown.get(
                "certification_points",
                stored_breakdown.get("certification_score", 0)
            ),

            "language_points": stored_breakdown.get(
                "language_points",
                stored_breakdown.get("language_score", 0)
            ),
        }

        # =========================
        # 5. مهارات المتقدم
        # =========================

        parsed_skills = []

        if (
            resume.parsed_data
            and isinstance(resume.parsed_data, dict)
        ):
            parsed_skills = (
                resume.parsed_data.get("skills", [])
                or []
            )

        normalized_resume_skills = {
            s.strip().lower()
            for s in parsed_skills
            if isinstance(s, str)
        }

        # =========================
        # 6. المهارات المطلوبة
        # =========================

        req_skills = job.required_skills or []

        if isinstance(req_skills, str):
            try:
                req_skills = json.loads(req_skills)
            except Exception:
                req_skills = [req_skills]

        # =========================
        # 7. المهارات المفقودة
        # =========================

        missing_skills = [
            skill
            for skill in req_skills
            if (
                isinstance(skill, str)
                and skill.strip().lower()
                not in normalized_resume_skills
            )
        ]

        # =========================
        # 8. التوصيات المهنية
        # =========================

        suggestions = []

        if missing_skills:
            suggestions.append(
                "حسّن السيرة الذاتية بإبراز أو تطوير المهارات التالية: "
                + ", ".join(missing_skills)
            )

        if (
            app.match_score is not None
            and float(app.match_score) < 60
        ):
            suggestions.append(
                "ركز على عرض الخبرات العملية والمشاريع المرتبطة مباشرة بالوظيفة."
            )

        # =========================
        # 9. إنشاء بطاقة التوصية
        # =========================
        

        rec_block = {
            "job_title": job.title,

            "match_score": app.match_score or 0.0,

            "breakdown": breakdown,

            "explainable_ai": xai_data,

            "missing_skills": missing_skills,

            "suggestions": suggestions
        }

        recommendations.append(rec_block)

    # =========================
    # 10. الاستجابة النهائية
    # =========================

    return {
        "recommendations": recommendations,

        "general_recommendations": [
            "حافظ على تحديث سيرتك الذاتية وإضافة الإنجازات العملية الواضحة.",
            "استخدم كلمات مفتاحية متوافقة مع متطلبات الوظيفة في قسم الخبرات.",
        ]
    }

@router.get("/applicant/status/{user_id}")
def get_applicant_applications(user_id: int, db: Session = Depends(get_db)):
    """
    دالة موثوقة لجلب طلبات المتقدم الحقيقية مع قراءة تفاصيل المقابلة من flag_reason
    """
    try:
        apps = db.query(Application).filter(Application.user_id == user_id).all()
        results = []
        
        for a in apps:
            job = db.query(Job).filter(Job.job_id == a.job_id).first()
            
            results.append({
                "job_title": job.title if job else "وظيفة عامة",
                "match_score": round(a.match_score, 2) if a.match_score else 0,
                # تمرير الحقول الحقيقية من قاعدة البيانات مباشرة إلى شاشة المتقدم
                "status": a.status if a.status else "review",
                "flag_reason": a.flag_reason if a.flag_reason else "⏳ طلبك قيد المراجعة الفنية حالياً"
            })
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/my-applications/{user_id}")
def get_user_applications(user_id: int, db: Session = Depends(get_db)):
    # جلب كافة طلبات التقديم الخاصة بهذا المستخدم حصراً
    applications = db.query(Application).filter(Application.user_id == user_id).all()
    
    result = []
    for app in applications:
        # جلب اسم الوظيفة المرتبطة بالطلب لذكرها في الإشعار
        job_title = app.job.title if app.job else "وظيفة غير محددة"
        
        # 🛡️ نظام صياغة الإشعارات الاحترافي الصارم بناءً على الحالة
        if app.status == "accepted":
            notification = f"🎉 تهانينا! يسعدنا إبلاغك بقبولك المبدئي لوظيفة '{job_title}'. سيقوم فريق الموارد البشرية بالتواصل معك قريباً لتحديد الخطوات التالية."
            status_color = "success"
        elif app.status == "rejected":
            notification = f"✉️ شكرًا لاهتمامك بالتقديم على وظيفة '{job_title}'. نأسف لإبلاغك بأنه لم يتم اختيارك للمرحلة القادمة هذه المرة، ونتمنى لك التوفيق في فرص مستقبلية."
            status_color = "error"
        elif app.status == "interview":
            notification = f"📅 تحديث هام! تم ترشيحك للمقابلة الشخصية لوظيفة '{job_title}'. يرجى مراجعة بريدك الإلكتروني بانتظام لتأكيد الموعد المحدد."
            status_color = "info"
        else:
            notification = f"⏳ طلبك لوظيفة '{job_title}' تحت المراجعة حالياً من قبل فريق الفرز الذكي والـ HR."
            status_color = "warning"
            
        # 🧠 Explainable AI للمتقدم فقط:
        # نتيجة المطابقة الكاملة محفوظة مسبقاً في score_breakdown عند التقديم.
        stored_match = app.score_breakdown if isinstance(app.score_breakdown, dict) else {}

        result.append({
            "application_id": app.application_id,
            "job_title": job_title,
            "status": app.status,
            "notification_message": notification,
            "status_color": status_color,
            "applied_at": app.created_at.strftime("%Y-%m-%d") if app.created_at else "اليوم",

            
        })
        
    return result   

# =================  مسار التحقق من التقديم السابق =================
@router.get("/check-submission")
def check_submission(user_id: int, job_id: int, db: Session = Depends(get_db)):
    """التحقق مما إذا كان المتقدم قد قدم على هذه الوظيفة من قبل"""
    existing_app = db.query(Application).filter(
        Application.user_id == user_id,
        Application.job_id == job_id
    ).first()
    
    if existing_app:
        return {"submitted": True, "application_id": existing_app.application_id, "status": existing_app.status}
    return {"submitted": False}

# مثال لمسار جلب وتصنيف المرشحين لوظيفة
@router.get("/jobs/{job_id}/top-candidates")
def get_top_ranked_candidates(job_id: int, db: Session = Depends(get_db)):
    # 1. جلب بيانات الوظيفة
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="الوظيفة غير موجودة")

    # 2. جلب أفضل 10 مرشحين من قاعدة البيانات بناءً على final_score الأولي
    applications = db.query(Application).filter(
        Application.job_id == job_id
    ).order_by(Application.final_score.desc()).limit(10).all()

    if not applications:
        return {"success": True, "candidates": []}

    # 3. تحويل طلبات التقديم إلى القائمة المطلوبة للـ Reranker
    candidates_data = []
    for app in applications:
        candidates_data.append({
            "application_id": app.id,
            "candidate_name": app.candidate_name,
            "initial_score": app.final_score,
            "resume_text": app.resume_clean_text,  # أو النص المستخرج
            "expanded_skills": app.matched_skills
        })

    # 4. تشغيل الـ Cross-Encoder لإعادة الترتيب الحاسم 🚀
    job_description_full = f"{job.title} - {job.description} - Required skills: {', '.join(job.required_skills or [])}"
    
    final_ranked_candidates = reranker.rerank(
        job_description=job_description_full,
        candidates=candidates_data
    )

    return {
        "success": True,
        "count": len(final_ranked_candidates),
        "candidates": final_ranked_candidates
    }

# =================  مسار جلب أرقام الوظائف التي قدم عليها المستخدم =================
@router.get("/user-applied-ids")
def get_user_applied_ids(user_id: int, db: Session = Depends(get_db)):
    """
    إرجاع قائمة بأرقام الوظائف التي تقدم إليها المستخدم في استعلام واحد سريع جداً
    """
    applied_ids = db.query(Application.job_id).filter(
        Application.user_id == user_id
    ).all()
    
    # تحويل نتيجة الاستعلام إلى قائمة أرقام مثل: [1, 5, 8]
    job_ids = [row[0] for row in applied_ids]
    
    return {"success": True, "applied_job_ids": job_ids}

# =================  مسار المعالجة الخلفية للـ AI =================
def process_application_ai_in_background(
    application_id: int, 
    resume_id: int, 
    full_file_path: str, 
    job_id: int, 
    user_id: int, 
    db_session_factory
):
    """
    دالة خلفية تنفذ كافة الحسابات المعقدة والدقيقة لمعمارية SRIE
    دون إبقاء المستخدم ينتظر أمام الشاشة.
    """
    db = db_session_factory()
    try:
        job = db.query(Job).filter(Job.job_id == job_id).first()
        resume = db.query(Resume).filter(Resume.resume_id == resume_id).first()
        application = db.query(Application).filter(Application.application_id == application_id).first()

        if not job or not resume or not application:
            return

        # 1️⃣ استخراج النص وتنظيفه
        result = extract_text_from_file(full_file_path)
        raw_text = result.get('raw_text', '')
        cleaned = clean_and_extract_metadata(raw_text)

        clean_str = cleaned.get('clean_text', str(cleaned)) if isinstance(cleaned, dict) else str(cleaned)

        # 🌐 كشف اللغة باستخدام lang_detector الموحد
        from srie.lang_detector import detect_language
        lang_info = detect_language(clean_str)
        detected_lang = lang_info.get('language', 'en')

        # 2️⃣ تجهيز قائمة مهارات الوظيفة
        job_skills = job.required_skills or []
        if isinstance(job_skills, str):
            try:
                job_skills = json.loads(job_skills)
            except Exception:
                job_skills = [s.strip() for s in job_skills.replace(",", " ").split() if s.strip()]

        if not job_skills:
            job_skills = [job.title]

        # 3️⃣ استخراج الكيانات المتقدمة بواسطة معمارية srie
        entities = extract_entities(clean_str, lang=detected_lang, custom_job_skills=job_skills)
        candidate_skills = entities.get('skills', [])
        candidate_exp = entities.get('experience_years', 0)

        # 4️⃣ تحضير سنوات الخبرة والأوزان الخاصة بالوظيفة
        required_exp = getattr(job, 'required_experience', getattr(job, 'experience_years', 0)) or 0

        candidate_degrees = entities.get('degrees', []) + entities.get('education', [])
        required_degree = getattr(job, 'required_degree', None) or getattr(job, 'education_level', None)
        raw_weights = job.weights if (job.weights and isinstance(job.weights, dict)) else {}

        # 🔄 توافق مع نظام الأوزان الجديد ذي المعايير الستة.
        def _weight_value(key, default):
            value = raw_weights.get(key, default)
            if value is None:
                value = default
            try:
                value = float(value)
            except (TypeError, ValueError):
                value = float(default)
            return value / 100.0 if value > 1 else value

        skills_w = _weight_value("skills", 35)
        exp_w = _weight_value("experience", 20)
        sem_w = _weight_value("keywords", raw_weights.get("semantic", 20))
        edu_w = _weight_value("education", 10)
        cert_w = _weight_value("certifications", 10)
        lang_w = _weight_value("languages", 5)

        # تطبيع الأوزان حتى يكون مجموعها 1.0.
        total_weight = skills_w + sem_w + exp_w + edu_w + cert_w + lang_w
        if total_weight <= 0:
            skills_w, sem_w, exp_w, edu_w, cert_w, lang_w = 0.35, 0.20, 0.20, 0.10, 0.10, 0.05
        else:
            skills_w /= total_weight
            sem_w /= total_weight
            exp_w /= total_weight
            edu_w /= total_weight
            cert_w /= total_weight
            lang_w /= total_weight

        formatted_weights = {
            "skills": skills_w,
            "semantic": sem_w,
            "experience": exp_w,
            "education": edu_w,
            "certifications": cert_w,
            "languages": lang_w
        }

        # 📜 الشهادات واللغات المطلوبة للوظيفة.
        required_certs = (
            getattr(job, "required_certifications", None)
            or getattr(job, "certifications", None)
            or []
        )
        required_langs = (
            getattr(job, "required_languages", None)
            or getattr(job, "languages", None)
            or []
        )

        def _ensure_list(value):
            if value is None:
                return []
            if isinstance(value, list):
                return value
            if isinstance(value, tuple):
                return list(value)
            if isinstance(value, str):
                try:
                    parsed = json.loads(value)
                    if isinstance(parsed, list):
                        return parsed
                except Exception:
                    pass
                return [x.strip() for x in value.replace(",", "\n").splitlines() if x.strip()]
            return []

        required_certs = _ensure_list(required_certs)
        required_langs = _ensure_list(required_langs)

        # 5️⃣ استدعاء محرك المطابقة الموحد بأسماء المعاملات الصريحة
        match = calculate_match(
            resume_text=clean_str,
            job_skills=job_skills,
            resume_skills=candidate_skills,
            required_exp=required_exp,
            candidate_exp=candidate_exp,
            required_degree=required_degree,
            candidate_degrees=candidate_degrees,
            required_certs=required_certs,
            required_langs=required_langs,
            weights=formatted_weights
        )

        # 6️⃣ الفحص العادل وتدقيق النتيجة
        match_final_score = match.get('final_rank', match.get('final_score', 0.0))
        audit = check_fairness(match_final_score, match)

        match_score_val = match.get('final_rank', match.get('final_score', 0.0))
        if 0 < match_score_val <= 1.0:
            match_score_val = match_score_val * 100.0

        is_flagged = True if match_score_val < 30 else audit.get('flagged', False)
        flag_reason_text = audit.get('reason', None) if audit.get('flagged') else None

        if match_score_val < 30:
            flag_reason_text = f"🚩 درجة مطابقة منخفضة جداً ({round(match_score_val, 1)}%) - تم الرفع التلقائي للمراجعة البشرية."

        # 7️⃣ تحديث قاعدة البيانات بالنتائج المحسوبة
        resume.parsed_data = entities
        
        # حفظ الدرجات والنصوص
        if hasattr(application, 'match_score'):
            application.match_score = round(match_score_val, 2)
        if hasattr(application, 'final_score'):
            application.final_score = round(match_score_val, 2)
            
        if hasattr(application, 'resume_clean_text'):
            application.resume_clean_text = clean_str
            
        if hasattr(application, 'matched_skills'):
            application.matched_skills = match.get('expanded_skills', candidate_skills)

        # 🌟 حفظ الـ breakdown والـ explainable_ai بوضوح
        application.score_breakdown = match  # القاموس الكامل من calculate_match
        
        if hasattr(application, 'explainable_ai'):
            application.explainable_ai = match.get('explainable_ai', {})

        application.flagged = is_flagged
        application.flag_reason = flag_reason_text
        
        if hasattr(application, 'status'):
            application.status = "processed"

        db.commit()

    except Exception as e:
        print(f"❌ خطأ أثناء تحليل السيرة في الخلفية: {str(e)}")
        if os.path.exists(full_file_path):
            os.remove(full_file_path)
        db.rollback()
    finally:
        db.close()


@router.get("/{application_id}/download-cv")
def download_candidate_cv(application_id: int, db: Session = Depends(get_db)):
    """
    مسار يتيح لمسؤول التوظيف تحميل السيرة الذاتية الأصلية للمرشح
    """
    application = db.query(Application).filter(Application.application_id == application_id).first()
    if not application or not application.resume:
        raise HTTPException(status_code=404, detail="السيرة الذاتية غير موجودة")

    file_path = application.resume.file_path
    
    if not file_path or not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="ملف السيرة الذاتية غير موجود على الخادم")

    return FileResponse(
        path=file_path, 
        filename=os.path.basename(file_path),
        media_type='application/octet-stream'
    )     

# ================= 🎯 مسار إحصائيات لوحة تحكم الأدمن =================
@router.get("/all")
def get_all_applications_for_admin(db: Session = Depends(get_db)):
    """
    مسار مخصص لـ Admin Panel لجلب كافة طلبات التقديم لحساب الإحصائيات العامة
    """
    try:
        apps = db.query(Application).all()
        return [
            {
                "application_id": app.application_id,
                "user_id": app.user_id,
                "job_id": app.job_id,
                "match_score": app.match_score if app.match_score else 0.0,
                "status": app.status
            }
            for app in apps
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))   