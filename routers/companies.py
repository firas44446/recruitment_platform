"""
راوتر إدارة بيانات الشركات: رفع وتحديث شعار الشركة
"""
import os
import uuid
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import Company, User, Recruiter
from config import UPLOAD_FOLDER

router = APIRouter(prefix="/companies", tags=["الشركات"])


@router.post("/{company_id}/logo")
def upload_company_logo(company_id: int, logo: UploadFile = File(...), db: Session = Depends(get_db)):
    """حفظ ملف الشعار في مجلد الرفع وتحديث حقل `logo_url` في جدول الشركات"""
    try:
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        ext = os.path.splitext(logo.filename)[1]
        filename = f"company_{company_id}_logo_{uuid.uuid4().hex}{ext}"
        save_path = os.path.join(UPLOAD_FOLDER, filename)

        with open(save_path, "wb") as f:
            f.write(logo.file.read())

        # تحديث مسار الشعار في قاعدة البيانات
        company = db.query(Company).filter(Company.company_id == company_id).first()
        if not company:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")

        company.logo_url = save_path
        db.add(company)
        db.commit()
        db.refresh(company)

        return {"company_id": company.company_id, "logo_url": company.logo_url}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/{company_id}")
def get_company(company_id: int, db: Session = Depends(get_db)):
    company = db.query(Company).filter(Company.company_id == company_id).first()
    if not company:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
    return {
        "company_id": company.company_id,
        "name": company.name,
        "description": company.description,
        "logo_url": company.logo_url,
        "industry": company.industry,
        "schema_name": company.schema_name,
        "weights": company.weights
    }



@router.get("/by-user/{user_id}")
def get_company_by_user(user_id: int, db: Session = Depends(get_db)):
    """حاول إيجاد سجل الشركة المرتبط بمستخدم معين (مالك أو موظف توظيف)."""
    # جلب المستخدم أولاً
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    # 1) محاولة الربط عبر schema_name = user.email
    company = db.query(Company).filter(Company.schema_name == user.email).first()
    if company:
        return {
            "company_id": company.company_id,
            "name": company.name,
            "logo_url": company.logo_url,
            "description": company.description,
            "industry": company.industry,
            "schema_name": company.schema_name,
            "weights": company.weights
        }

    # 2) محاولة الربط عبر اسم المستخدم == اسم الشركة
    company = db.query(Company).filter(Company.name == user.full_name).first()
    if company:
        return {
            "company_id": company.company_id,
            "name": company.name,
            "logo_url": company.logo_url,
            "description": company.description,
            "industry": company.industry,
            "schema_name": company.schema_name,
            "weights": company.weights
        }

    # 3) إذا كان المستخدم موظف توظيف (Recruiter) حاول ربطه بشركته
    recruiter = db.query(Recruiter).filter(Recruiter.user_id == user_id).first()
    if recruiter:
        company = db.query(Company).filter(Company.company_id == recruiter.company_id).first()
        if company:
            return {
                "company_id": company.company_id,
                "name": company.name,
                "logo_url": company.logo_url,
                "description": company.description,
                "industry": company.industry,
                "schema_name": company.schema_name,
                "weights": company.weights
            }

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No company associated with this user")
