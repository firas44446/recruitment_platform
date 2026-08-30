"""
راوتر الوظائف (Jobs Router)
يتعامل مع إنشاء وعرض الوظائف بشكل ديناميكي وآمن.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text  # 👈 1️⃣ استيراد text هنا لحل مشكلة الخطأ تماماً
from backend.database import get_db
from backend.models import Job
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter(prefix="/jobs", tags=["الوظائف"])

# نموذج البيانات المستخدم في إنشاء وظيفة
class JobCreate(BaseModel):
    title: str
    description: str
    required_skills: List[str]
    weights: dict
    company_id: int = 1  # افتراضي
    location: Optional[str] = None
    experience_required: Optional[int] = None
    education_required: Optional[str] = None

@router.post("/create", status_code=status.HTTP_201_CREATED)
def create_job(job: JobCreate, db: Session = Depends(get_db)):
    """
    إنشاء وظيفة جديدة بشكل آمن من لوحة مسؤول التوظيف مع تلبية شروط جدول الشركات
    """
    target_company_id = job.company_id

    try:
        # 1️⃣ التحقق مما إذا كان المعرف 1 موجود في جدول الشركات
        company_exists = db.execute(
            text("SELECT company_id FROM companies WHERE company_id = :comp_id"),
            {"comp_id": target_company_id}
        ).first()
        
        # إذا لم تكن هناك شركة، نقوم بإنشائها مع وضع قيم للحقول الإلزامية مثل schema_name
        if not company_exists:
            first_company = db.execute(text("SELECT company_id FROM companies LIMIT 1")).first()
            if first_company:
                target_company_id = first_company[0]
            else:
                # 💡 نقوم بطلب الإدخال مع تزويد حقل schema_name بقيمة افتراضية 'public' أو 'default' لمنع الـ NotNullViolation
                db.execute(
                    text("""
                        INSERT INTO companies (company_id, name, schema_name) 
                        VALUES (:comp_id, :name, :schema) 
                        ON CONFLICT (company_id) DO NOTHING
                    """),
                    {"comp_id": 1, "name": "شركة التوظيف الافتراضية", "schema": "public"}
                )
                db.commit()
                target_company_id = 1

        # 2️⃣ الآن نقوم بحفظ الوظيفة بأمان تام
        new_job = Job(
            title=job.title,
            description=job.description,
            required_skills=job.required_skills,
            weights=job.weights,
            company_id=target_company_id,
            location=job.location,
            experience_required=job.experience_required,
            education_required=job.education_required
        )
        
        db.add(new_job)
        db.commit()
        db.refresh(new_job)
        return {"message": "تم إنشاء الوظيفة بنجاح", "job_id": new_job.job_id}

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"خطأ داخلي في خادم قاعدة البيانات: {str(e)}"
        )


@router.get("/")
def list_jobs(company_id: Optional[int] = None, db: Session = Depends(get_db)):
    """
    قائمة الوظائف المنشورة. يمكن فلترة الوظائف بحسب الشركة إذا تم تمرير company_id.
    """
    query = db.query(Job).filter(Job.status == "open")
    if company_id is not None:
        query = query.filter(Job.company_id == company_id)
    jobs = query.all()
    
    result = []
    for j in jobs:
        # استعلام سريع لجلب اسم الشركة بناءً على company_id لتغذية حقل company_name في الواجهة
        company_name = "غير محدد"
        location_val = "عن بعد"  # قيمة افتراضية للواجهة
        
        if j.company_id:
            from sqlalchemy import text
            company_row = db.execute(
                text("SELECT name FROM companies WHERE company_id = :comp_id"),
                {"comp_id": j.company_id}
            ).first()
            if company_row:
                company_name = company_row[0]

        # بناء القاموس بكافة المفاتيح التي تبحث عنها لوحة المتقدمين (applicant_portal)
        result.append({
            "id": j.job_id,
            "title": j.title,
            "description": j.description,        # 👈 إرسال الوصف الفعلي المسجل بقاعدة البيانات
            "company_name": company_name,        # 👈 المفتاح المطابق للواجهة لطباعة اسم الشركة
            "location": location_val,            # 👈 المفتاح المطابق للموقع
            "skills": j.required_skills,         # 👈 المهارات المطلوبة
            "weights": j.weights,                 # 👈 الأوزان الديناميكية
            "created_at": str(j.created_at)
        })
        
    return result

