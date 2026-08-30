from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from config import DATABASE_URL

# 1. محرك الاتصال بقاعدة البيانات PostgreSQL
engine = create_engine(DATABASE_URL)

# 2. مصنع الجلسات
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# 3. الأساس لجميع النماذج
Base = declarative_base()

# 4. دالة مساعدة للحصول على جلسة
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
