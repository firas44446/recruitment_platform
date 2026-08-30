# 🚀 منصة التوظيف الذكية ومحرك مطابقة السير الذاتية (SRIE Engine)
### Smart Recruitment Platform & Intelligent Resume Inspection Engine

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-336791.svg)](https://www.postgresql.org/)
[![Sentence-Transformers](https://img.shields.io/badge/NLP-Sentence--Transformers%20%26%20FAISS-orange.svg)](https://huggingface.co/sentence-transformers)

[اللغة العربية](#-عن-المشروع-باللغة-العربية) | [English Version](#-about-the-project-english)

---

## 🇸🇦 عن المشروع (باللغة العربية)

**منصة التوظيف الذكية (SRIE Engine)** هي نظام خلفي (Backend API) متكامل ومتعدد الشركات، مبني باستخدام **FastAPI** و **PostgreSQL**. يهدف النظام إلى أتمتة عملية الفرز والتوافق بين السير الذاتية (Resumes) ومتطلبات الوظائف المتاحة باستخدام خوارزميات الذكاء الاصطناعي والمعالجة اللغوية الطبيعية (NLP).

## 🌟 المميزات الرئيسية لمحرك المطابقة (SRIE Core Features)

### 🎯 1. نظام المطابقة متعدد الأبعاد (Multi-Criteria Weighted Ranking)
لا يكتفي المحرك بالمطابقة النصية البسيطة، بل يخضع كل متقدم لتقييم دقيق يعتمد على **6 أوزان ومعايير رئيسية** مُستخرجة بدقة من السيرة الذاتية لضمان أعلى جودة مفاضلة:

* **🛠️ المهارات (Skills Score - 35%):** المطابقة المباشرة والدلالية للمهارات الأساسية المطلوبة بعد توسيعها وتدقيقها.
* **🧠 التشابه الدلالي للنص (Semantic Score - 20%):** قياس درجة التوافق العميق بين النص الكامل للسيرة الذاتية والوصف الوظيفي عبر متجهات SBERT.
* **💼 سنوات الخبرة (Experience Score - 20%):** تقييم مدى ملاءمة سنوات الخبرة العملية للمتقدم مقارنة بالسنوات المطلوبة للوظيفة.
* **🎓 المؤهل العلمي (Education Score - 10%):** مطابقة الدرجة العلمية (بكالوريوس، ماجستير، دكتوراه...) بناءً على سلم مستويات أكاديمي مُحدد.
* **📜 الشهادات المهنية (Certifications Score - 10%):** التحقق من وجود الشهادات المعتمدة والمطلوبة لل شغل الشاغر.
* **🌐 اللغات (Languages Score - 5%):** قياس مدى توافق اللغات التي يتقنها المتقدم مع المتطلبات اللغوية للوظيفة.

> 💡 **ملاحظة:** الأوزان قابلة للتعديل والتخصيص (`weights`) بحسب أولويات مسؤولي التوظيف لكل وظيفة على حدة.

---

### 🔮 2. طبقة الذكاء الاصطناعي القابل للشرح (Explainable AI - XAI)
يقدم المحرك شفافية كاملة لنظام التقييم من خلال توفير رؤية مزدوجة مخصصة:
* **رؤية مسؤول التوظيف (Recruiter View):** تفكيك الدرجة النهائية (`final_rank`) وإظهار المساهمة الرقمية لكل وزن من الأوزان الستة مع ملخص المهارات المتوفرة والناقصة.
* **رؤية المتقدم (Candidate View):** تقديم تقرير تفاعلي يشمل حالة التوافق، المهارات المتطابقة، والنصائح الإرشادية للمهارات الواجب تطويرها لسد الفجوة.

---

### 🕸️ 3. التوسع الهرمي عبر شبكة المهارات (Dynamic Skill Graph)
يتعرف المحرك على العلاقات الضمنية بين المهارات والتقنيات (مثل ربط `FastAPI` بـ `Python` و`Backend Development`) لتطوير وعي المحرك بالخبرات المترابطة حتى لو لم تُذكر بصلابة في النص.

---

### ⚡ 4. البحث الفائق والتصنيف الدقيق (FAISS & Cross-Encoder Reranking)
* **تخزين وتكشيف المتجهات (FAISS Vector Store):** بحث سريع جداً عن أفضل المرشحين دلالياً.
* **إعادة الترتيب الدقيق (Reranker):** استخدام نموذج `Cross-Encoder` لإعادة ترتيب المرشحين الأعلى تقييماً بدقة متناهية.

### 🌟  المميزات الرئيسية للمنصة (عام)
* **معمارية متعددة الأدوار والشركات:** دعم كامل لإدارة الشركات، مسؤولي التوظيف (Recruiters)، والمتقدمين (Applicants).
* **محرك مطابقة مزدوج (Hybrid Matching Engine):**
  * **النمط التقليدي (Legacy):** يعتمد على مطابقة النصوص واستخراج الكلمات المفتاحية والمهارات المحددة (`Camel-Tools`, `SpaCy`, `Regex`).
  * **النمط الدلالي (Semantic):** يعتمد على البحث المتجهي بالبُعد الدلالي عبر `Sentence-Transformers` وفهرسة `FAISS` لحساب تشابه السياق والمعنى.
* **استخراج نصوص شامل:** دعم قراءة ومعالجة صيغ السير الذاتية المختلفة (`PDF`, `DOCX`).
* **فحص الفجوات وتحديد الحالات المشكوك بها:** اكتشاف الثغرات في مهارات المتقدم وتحديد الطلبات التي تحتاج مراجعة بشرية.
* **تلقائية قاعدة البيانات:** آلية مدمجة لإصلاح وتسلسل المفاتيح الرئيسية في PostgreSQL لتجنب تعارض البيانات.

---

### 🏗️ المعمارية الهيكلية الكلية للمشروع (Project Structure)

```text
.
recruitment_platform/
├── backend/                # المنطق البرمجي، الاتصال بقاعدة البيانات، والنماذج
│   ├── database.py         # إعدادات الاتصال والسيشن عبر SQLAlchemy
│   └── models.py           # نماذج الجداول (Users, Jobs, Applications, Companies, Resumes)
├── data/                   # قواعد بيانات المهارات المعرفية
│   ├── skills_kb_ar.json   # قاموس المهارات المعتمد باللغة العربية
│   └── skills_kb_en.json   # قاموس المهارات المعتمد باللغة الإنجليزية
├── routers/                # مسارات الـ API العامة (Endpoints)
│   ├── applications.py     # معالجة طلبات التقديم والتدقيق
│   ├── auth.py             # المصادقة، التشفير، وإدارة الحسابات
|   ├── admin.py            # احصائيات النظام
│   ├── companies.py        # إدارة بيانات الشركات
│   ├── jobs.py             # إدارة الوظائف ومتطلباتها
│   └── srie.py             # مسارات محرك التحليل والمطابقة (SRIE Router)
├── srie/                   # 🧠 محرك المعالجة الذكي (Smart Resume Inspection Engine)
│   ├── __init__.py         # حزمة المحرك وتصدير الوظائف الرئيسية
│   ├── config.py           # إعدادات ونماذج المعالجة المعتمدة (SBERT Models Config)
│   ├── extractor.py        # استخراج النصوص والكيانات من الملفات (PDF/DOCX)
│   ├── parser.py           # تحليل وقراءة الملفات واستخلاص المحتوى النصي
│   ├── cleaner.py          # تنظيف النصوص واستخراج البيانات الوصفية (Metadata)
│   ├── lang_detector.py    # التعرف على لغة السيرة الذاتية (عربي/إنجليزي/مختلط)
│   ├── normalizer.py      # توحيد النص لغوياً والمعالجة للهمزات والأحرف (Normalization)
│   ├── embedder.py        # توليد المتجهات الدلالية عبر Sentence-Transformers (EmbeddingService)
│   ├── representation.py  # بناء البروفايل الدلالي المخصص للأقسام (Semantic Profile Builder)
│   ├── matcher.py          # محرك المطابقة الموحد متعدد الأبعاد وتقديم الشرح (Explainable AI - XAI)
│   ├── reranker.py         # إعادة الترتيب الدقيق عبر Cross-Encoder
│   ├── skill_graph.py      # Dynamic Skill Graph للتوسع الهرمي وحساب شبكة المهارات
│   ├── vector_store.py     # محرك FAISS للبحث السريع وتخزين المتجهات
│   ├── routers.py          # راوتر خدمات SRIE الداخلية الداعمة للمحرك
│   └── auditor.py        # التدقيق والتحقق من صحة بيانات التقديم
├── portals/                # 💻 واجهات المستخدم التفاعلية (Streamlit Portals)
|   ├──pages/
|       ├── __init__.py         # حزمة الواجهات التفاعلية
|       ├── hr_dashboard.py     # لوحة تحكم مسئول التوظيف (إدارة الوظائف والمفاضلة)
|       ├── applicant_portal.py # بوابة المتقدم (رفع السيرة الذاتية واختبار الفجوات)
|       ├── admin_panel.py       # لوحة تحكم مدير النظام.
|       └── company_dashboard.py       #  لوحة  تحكم الشركة  
|   ├──login.py  # بوابة تسجيل الدخول
├── config.py               # إعدادات البيئة والمفاتيح السرية المتغيرة (Environment Config)
├── main.py                 # نقطة الانطلاق الرئيسية لتطبيق FastAPI
├── requirements.txt        # الاعتماديات والمكتبات البرمجية للمشروع
├── run.bat                 # سكريبت التشغيل السريع
└── README.md               # التوثيق الشامل للمشروع


🛠️ التقنيات المستخدمة (Tech Stack)
Backend: FastAPI, Uvicorn, Pydantic, SQLAlchemy, PostgreSQL.

NLP & Data Science: SpaCy, Camel-Tools, Sentence-Transformers, FAISS, Scikit-learn, Pandas, PyPDF2, pdfplumber, python-docx.

Authentication & Security: Passlib (Bcrypt), PyJWT, Python-Dotenv.

⚡طريقة التشغيل (Setup & Installation)
1️⃣ استنسخ المستودع (Clone Repository)

git clone [https://github.com/firas44446/recruitment_platform.git](https://github.com/firas44446/recruitment_platform.git)
cd recruitment_platform

2️⃣ أنشئ البيئة الوهمية وقم بتفعيلها (Virtual Environment)
Bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On Linux/macOS
python3 -m venv venv
source venv/bin/activate

3️⃣ ثبّت المكتبات المطلوبة (Install Requirements)
Bash
pip install -r requirements.txt

4️⃣ إعداد متغيرات البيئة (Environment Variables)
قم بإنشاء ملف .env في جذر المشروع بناءً على .env.example:

Bash
cp .env.example .env

5️⃣ تشغيل النظام (Run System)
تشغيل خادم الـ API الخلفي:

Bash
uvicorn main:app --reload --port 8000
يمكنك تفقّد التوثيق التفاعلي للـ API عبر: http://localhost:8000/docs

تشغيل المنصة لتسجيل الدخول وعرض الواجهات عبر streamlit :
Bash
streamlit run portals/login.py


## 📌 About the Project

**SRIE (Semantic Recruitment Intelligence Engine)** is an AI-powered, next-generation recruitment and candidate-job matching system designed to revolutionize how HR teams evaluate resumes. 

Unlike traditional Applicant Tracking Systems (ATS) that rely solely on surface-level keyword matching, SRIE leverages advanced Natural Language Processing (NLP), Deep Learning embeddings, and a dynamic knowledge graph to perform a deep semantic evaluation of candidates against job specifications.

---

### 🌟 Key Capabilities & Architectural Highlights

#### 🎯 1. Multi-Criteria Weighted Ranking System (6-Dimension Evaluation)
At the heart of SRIE (`srie/matcher.py`) is a multi-dimensional scoring engine that evaluates candidates based on **6 weighted criteria** extracted directly from their resume:

* 🛠️ **Skills Alignment (35%):** Exact and semantic skill matching powered by dynamic graph expansion.
* 🧠 **Full-Text Semantic Similarity (20%):** Deep context analysis between the resume and job description using SBERT sentence-transformers.
* 💼 **Experience Match (20%):** Quantitative comparison of candidate's relevant years of experience against the required criteria.
* 🎓 **Educational Qualification (10%):** Hierarchical academic degree mapping (Diploma, Bachelor's, Master's, PhD).
* 📜 **Certifications Coverage (10%):** Automated detection and matching of required professional certificates.
* 🌐 **Language Proficiency (5%):** Evaluation of candidate language skills relative to job requirements.

> 💡 *Note: Feature weights are fully customizable to align with specific hiring priorities.*

---

#### 🔮 2. Explainable AI (XAI) Engine
SRIE provides complete transparency into every matching decision:
* **Recruiter View:** Granular breakdowns of the total `final_rank`, itemizing exact point contributions from all 6 dimensions alongside missing vs. matched skills.
* **Candidate View:** Actionable feedback outlining match status, skill compatibility, and targeted recommendations for bridging professional skill gaps.

---

#### 🕸️ 3. Dynamic Skill Graph Expansion
Powered by `srie/skill_graph.py`, the engine builds hierarchical relationships across tech stacks (e.g., automatically inferring that expertise in `FastAPI` implies proficiency in `Python` and `Backend Development`).

---

#### ⚡ 4. High-Performance Vector Search & Precision Reranking
* **FAISS Vector Store (`srie/vector_store.py`):** Ultra-fast index filtering for large candidate pools.
* **Cross-Encoder Reranker (`srie/reranker.py`):** Deep secondary reranking to ensure top candidate precision.

🛠️ Tech Stack
Backend: FastAPI, Uvicorn, Pydantic, SQLAlchemy, PostgreSQL.

Frontend: Streamlit, Pandas.

NLP & ML: SpaCy, Camel-Tools, Sentence-Transformers, FAISS, Scikit-learn, pdfplumber, python-docx.

Security: Passlib (Bcrypt), Python-Dotenv.
