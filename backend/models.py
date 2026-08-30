"""
نماذج قاعدة البيانات (SQLAlchemy Models)
كل كلاس = جدول في PostgreSQL
"""

from sqlalchemy import (
    Column, Integer, String, Float, JSON, Boolean,
    DateTime, ForeignKey, Enum, text
)
from sqlalchemy.orm import relationship
from backend.database import Base
import enum
import datetime


# ========== أنواع المستخدمين ==========
class UserType(str, enum.Enum):
    applicant = "applicant"
    recruiter = "recruiter"
    admin = "admin"


# ========== جدول المستخدمين ==========
class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255))
    user_type = Column(Enum(UserType), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    resumes = relationship("Resume", back_populates="user")
    applications = relationship("Application", back_populates="user", foreign_keys="Application.user_id")


# ========== جدول الشركات ==========
class Company(Base):
    __tablename__ = "companies"

    company_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    description = Column(String)
    logo_url = Column(String(500))
    industry = Column(String(255))
    schema_name = Column(String(50), unique=True, nullable=False)
    weights = Column(JSON)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


# ========== جدول مسؤولي التوظيف ==========
class Recruiter(Base):
    __tablename__ = "recruiters"

    recruiter_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    company_id = Column(Integer, ForeignKey("companies.company_id"))
    role = Column(String(20))


# ========== جدول الوظائف ==========
class Job(Base):
    __tablename__ = "jobs"

    job_id = Column(Integer, primary_key=True, autoincrement=True)
    company_id = Column(Integer, ForeignKey("companies.company_id"))
    title = Column(String(255), nullable=False)
    description = Column(String)
    required_skills = Column(JSON)
    education_required = Column(String(255))
    experience_required = Column(Integer)
    location = Column(String(255))
    weights = Column(JSON)
    status = Column(String(20), default="open")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


# ========== جدول السير الذاتية ==========
class Resume(Base):
    __tablename__ = "resumes"

    resume_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    file_path = Column(String(500))
    parsed_data = Column(JSON)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="resumes")


# ========== جدول التقديمات ==========
class Application(Base):
    __tablename__ = "applications"

    application_id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(Integer, ForeignKey("users.user_id"))
    job_id = Column(Integer, ForeignKey("jobs.job_id"))
    resume_id = Column(Integer, ForeignKey("resumes.resume_id"))

    match_score = Column(Float)
    score_breakdown = Column(JSON)

    status = Column(String(20), default="applied")

    flagged = Column(Boolean, default=False)
    flag_reason = Column(String)

    reviewed_by = Column(Integer, ForeignKey("users.user_id"))

    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship(
        "User",
        back_populates="applications",
        foreign_keys=[user_id]
    )
    job = relationship("Job", foreign_keys=[job_id])
    resume = relationship("Resume", foreign_keys=[resume_id])


# ========== جدول المقابلات ==========
class Interview(Base):
    __tablename__ = "interviews"

    interview_id = Column(Integer, primary_key=True, autoincrement=True)
    application_id = Column(Integer, ForeignKey("applications.application_id"))
    type = Column(String(20))
    link = Column(String(500))
    address = Column(String)
    scheduled_at = Column(DateTime)
    status = Column(String(20), default="scheduled")


# ========== جدول الإشعارات ==========
class Notification(Base):
    __tablename__ = "notifications"
    notification_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    title = Column(String(255))
    body = Column(String)
    type = Column(String(20), default="info")
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


# ========== جدول التوصيات ==========
class Recommendation(Base):
    __tablename__ = "recommendations"

    recommendation_id = Column(Integer, primary_key=True, autoincrement=True)
    application_id = Column(Integer, ForeignKey("applications.application_id"))
    user_id = Column(Integer, ForeignKey("users.user_id"))
    recommended_skills = Column(JSON)
    recommended_courses = Column(JSON)
    alternative_jobs = Column(JSON)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)