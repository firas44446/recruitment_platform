"""
راوتر المصادقة المطور - بعد معالجة أخطاء التشفير وفصل صلاحيات Admin المنصة
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel
from passlib.context import CryptContext

from backend.database import get_db
from backend.models import User, UserType, Company, Recruiter

router = APIRouter(prefix="/auth", tags=["المصادقة"])

# إعداد خوارزميات التشفير الموحدة
pwd_context = CryptContext(schemes=["pbkdf2_sha256", "bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """التحقق من كلمة المرور سواء كانت مشفرة أو نص عادي للتوافق"""
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        return plain_password == hashed_password

def get_password_hash(password: str) -> str:
    """تشفير كلمة المرور"""
    return pwd_context.hash(password)

class UserRegister(BaseModel):
    username: str  
    email: str
    password: str
    role: str      # 'applicant' أو 'company' أو 'recruiter'
    company_id: Optional[int] = None


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(user_data: UserRegister, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="البريد الإلكتروني مسجل بالفعل لمستخدم آخر."
        )

    role_sent = user_data.role.strip().lower()
    
    if role_sent == "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="لا يمكن إنشاء حساب Admin من خلال واجهة التسجيل."
        )

    # 💡 الإصلاح: إذا كان الإرسال كـ company أو recruiter، نقوم بتعيين Enum المناسب
    target_role = "recruiter" if role_sent in ["company", "recruiter"] else "applicant"

    db_role = None
    for enum_item in UserType:
        if enum_item.value.lower() == target_role:
            db_role = enum_item
            break

    if not db_role:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="فشل تحديد رتبة النظام المتوافقة."
        )

    new_user = User(
        full_name=user_data.username,
        email=user_data.email,
        password_hash=get_password_hash(user_data.password),
        user_type=db_role  
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        company_id = user_data.company_id
        company_logo = None
        recruiter_role = "recruiter"
        
        # 💡 في حال تسجيل شركة جديدة كمالك رئيسي
        if role_sent == "company":
            recruiter_role = "company_admin"
            company_name = new_user.full_name or "شركة جديدة"
            schema_name = new_user.email
            new_company = Company(
                name=company_name,
                description="",
                logo_url="",
                industry="",
                schema_name=schema_name,
                weights={}
            )
            db.add(new_company)
            db.commit()
            db.refresh(new_company)
            company_id = new_company.company_id
            company_logo = new_company.logo_url
            
        # 💡 ربطه بالشركة (سواء مالك شركة أو موظف توظيف جديد)
        if company_id:
            recruiter = Recruiter(
                user_id=new_user.user_id,
                company_id=company_id,
                role=recruiter_role
            )
            db.add(recruiter)
            db.commit()

        response_payload = {
            "access_token": f"jwt-session-token-for-{new_user.user_id}",
            "token_type": "bearer",
            "user_id": new_user.user_id,
            "role": role_sent,  # إرجاع الدور الصريح القادم من الواجهة
            "full_name": new_user.full_name,
            "email": new_user.email,
            "message": "تم إنشاء الحساب بنجاح."
        }
        if company_id:
            response_payload["company_id"] = company_id
            response_payload["company_logo"] = company_logo

        return response_payload
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail="حدث خطأ أثناء حفظ البيانات في الخادم."
        )


@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    تسجيل الدخول وإرجاع الدور الحقيقي للمستخدم بدقة
    """
    user = db.query(User).filter(User.email == form_data.username).first()
    
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="بيانات الدخول غير صحيحة."
        )

    if hasattr(user, "is_active") and not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="🚫 هذا الحساب معطل حالياً من قبل إدارة المنصة. يرجى التواصل مع الدعم الفني."
        )

    frontend_role = user.user_type.value

    response_data = {
        "access_token": f"jwt-session-token-for-{user.user_id}",
        "token_type": "bearer",
        "user_id": user.user_id,
        "role": frontend_role,
        "full_name": user.full_name,
        "email": user.email
    }

    if user.user_type == UserType.admin:
        company = db.query(Company).filter(Company.schema_name == user.email).first()
        if company:
            response_data["company_id"] = company.company_id
            response_data["company_logo"] = company.logo_url
            response_data["company_name"] = company.name

    # 💡 التحقق الدقيق هل المستخدم هو مالك الشركة أم موظف HR عادي
    if user.user_type == UserType.recruiter:
        recruiter = db.query(Recruiter).filter(Recruiter.user_id == user.user_id).first()
        if recruiter:
            response_data["company_id"] = recruiter.company_id
            
            # إذا كانت رتبته داخل جدول Recruiter هي مالك الشركة (company_admin) نرجع الدور 'company'
            if recruiter.role == "company_admin":
                response_data["role"] = "company"
            else:
                response_data["role"] = "recruiter"

            company = db.query(Company).filter(Company.company_id == recruiter.company_id).first()
            if company:
                response_data["company_logo"] = company.logo_url
                response_data["company_name"] = company.name

    return response_data


@router.get("/users")
def list_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    results = []
    for u in users:
        results.append({
            "id": u.user_id, 
            "name": u.full_name, 
            "email": u.email, 
            "type": u.user_type.value,
            "is_active": getattr(u, "is_active", True)
        })
    return results

@router.put("/users/{user_id}/status")
def toggle_user_status(user_id: int, is_active: bool, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    
    user.is_active = is_active
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return {"success": True, "is_active": user.is_active}

@router.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    
    db.delete(user)
    db.commit()
    return {"success": True, "message": "تم حذف الحساب نهائياً من قاعدة البيانات."}