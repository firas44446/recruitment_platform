"""
الملف الرئيسي للمنصة المطور
يشغل خادم FastAPI، يضبط إعدادات الـ CORS، ويربط جميع الراوترات بشكل محمي.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from backend.database import engine, Base
from routers import auth, jobs, applications, companies, srie


# 🔥 1️⃣ تصفير وإسقاط جميع الجداول القديمة ببياناتها العالقة تماماً
#Base.metadata.drop_all(bind=engine)

# 2️⃣ إعادة إنشاء الجداول تلقائياً من جديد ولكن فارغة ونظيفة 100%
Base.metadata.create_all(bind=engine)

# 2.1️⃣ إصلاح تسلسل الأرقام التلقائي لحقول الـ SERIAL في PostgreSQL
if engine.dialect.name == "postgresql":
    with engine.connect() as conn:
        seq_targets = [
            ("companies", "company_id"),
            ("users", "user_id"),
            ("recruiters", "recruiter_id"),
            ("jobs", "job_id"),
            ("resumes", "resume_id"),
            ("applications", "application_id"),
            ("interviews", "interview_id"),
            ("notifications", "notification_id"),
            ("recommendations", "recommendation_id")
        ]
        for table_name, pk_col in seq_targets:
            seq_name = conn.execute(
                text("SELECT pg_get_serial_sequence(:table, :column)"),
                {"table": table_name, "column": pk_col}
            ).scalar()
            if seq_name:
                max_value = conn.execute(
                    text(f"SELECT COALESCE(MAX({pk_col}), 0) FROM {table_name}")
                ).scalar() or 0
                if max_value > 0:
                    conn.execute(text(f"SELECT setval('{seq_name}', :max_value, true)"), {"max_value": max_value})
                else:
                    conn.execute(text(f"SELECT setval('{seq_name}', 1, false)"))
        conn.commit()

# 2️⃣ إنشاء تطبيق FastAPI
app = FastAPI(
    title="منصة التوظيف الذكية API",
    description="النظام الخلفي لإدارة التوظيف متعدد الشركات وفحص السير الذاتية ذكياً",
    version="1.0.0"
)

# 3️⃣ 🌟 إضافة حامي الـ CORS (حل مشكلة حظر اتصال Streamlit بالسيرفر)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # في بيئة التطوير يسمح لـ Streamlit بالوصول من أي منفذ
    allow_credentials=True,
    allow_methods=["*"],  # السماح بجميع العمليات (GET, POST, PUT, DELETE)
    allow_headers=["*"],  # السماح بجميع ترويسات الطلبات
)

# 4️⃣ 🛠️ تضمين الراوترات مع تحديد البادئات والوسوم لتنظيم الـ Swagger Docs
app.include_router(auth.router, tags=["المصادقة والحسابات (Auth)"])
app.include_router(jobs.router, tags=["إدارة الوظائف (Jobs)"])
app.include_router(applications.router, tags=["طلبات التقديم والتحليل (Applications)"])
app.include_router(companies.router, tags=["إدارة الشركات (Companies)"])
app.include_router(srie.router, tags=["محرك التحليل والمطابقة (SRIE Engine)"])


# 5️⃣ صفحة البداية الاسترشادية للمطورين
@app.get("/", tags=["الرئيسية"])
def root():
    return {
        "status": "online",
        "message": "أهلاً بك في نظام منصة التوظيف الذكية الخلفي (FastAPI)",
        "documentation": "توجه إلى /docs لرؤية التوثيق التفاعلي وتجربة المسارات حياً",
        "endpoints_preview": {
            "المصادقة (Auth)": {
                "تسجيل حساب جديد": "/auth/register",
                "تسجيل الدخول": "/auth/login",
                "قائمة المستخدمين": "/auth/users"
            },
            "الوظائف (Jobs)": {
                "جلب كل الوظائف": "/jobs/",
                "إنشاء وظيفة جديدة": "/jobs/create"
            },
            "التقديم والتدقيق (Applications)": {
                "تقديم طلب جديد": "/applications/apply",
                "الحالات المشكوك فيها (للمراجع)": "/applications/flagged"
            }
        }
    }