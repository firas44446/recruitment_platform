"""
لوحة تحكم مسؤول التوظيف (HR Dashboard) - نسخة محسنة السرعة والأداء
"""

import streamlit as st
import os
import pandas as pd
import requests
import json

# 1️⃣ 🌟 إعدادات الصفحة - يجب أن تكون أول أمر برمجي في الملف تماماً وقبل أي عنوان!
st.set_page_config(
    page_title="لوحة مسؤول التوظيف",
    page_icon="🖥️",
    layout="wide"
)

st.markdown("""
<style>
    /* 1. استيراد خط Tajawal الأنيق من Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800&display=swap');

    html, body, [class*="css"], .stApp {
        font-family: 'Tajawal', sans-serif !important;
        background-color: #f8fafc;
    }

    /* 2. تحسين تصميم الشريط الجانبي (Sidebar) */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%) !important;
        border-left: 1px solid rgba(255, 255, 255, 0.08);
    }
    section[data-testid="stSidebar"] * {
        color: #f1f5f9 !important;
    }
    section[data-testid="stSidebar"] .stButton > button {
        background: rgba(255, 255, 255, 0.07) !important;
        color: #ffffff !important;
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
        border-radius: 10px !important;
        transition: all 0.3s ease !important;
    }
    section[data-testid="stSidebar"] .stButton > button:hover {
        background: rgba(255, 255, 255, 0.18) !important;
        border-color: #38bdf8 !important;
        transform: translateY(-2px);
    }

    /* 3. تنسيق أزرار التنقل الرئيسية بين الأقسام */
    div[data-testid="stHorizontalBlock"] .stButton > button {
        border-radius: 12px !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        padding: 0.6rem 1rem !important;
        transition: all 0.25s ease-in-out !important;
        box-shadow: 0 2px 4px rgba(0,0,0,0.04) !important;
    }
    div[data-testid="stHorizontalBlock"] .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 15px rgba(0,0,0,0.1) !important;
    }

    /* 4. تصميم كروت التوسيع (st.expander) تأثير Glassmorphism */
    div[data-testid="stExpander"] {
        background: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 14px !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.03) !important;
        margin-bottom: 1rem !important;
        overflow: hidden !important;
        transition: border-color 0.2s ease !important;
    }
    div[data-testid="stExpander"]:hover {
        border-color: #cbd5e1 !important;
    }

    /* 5. تحسين مؤشرات الأرقام (st.metric) */
    div[data-testid="stMetricValue"] {
        font-size: 1.8rem !important;
        font-weight: 800 !important;
        color: #0f172a !important;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.9rem !important;
        color: #64748b !important;
        font-weight: 600 !important;
    }

    /* 6. تنسيق جداول البيانات (st.dataframe) */
    div[data-testid="stDataFrame"] {
        background: #ffffff !important;
        border-radius: 12px !important;
        padding: 6px !important;
        border: 1px solid #e2e8f0 !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.02) !important;
    }

    /* 7. جمالية سلايدر الأوزان (stSlider) */
    div[data-testid="stSlider"] {
        background: #ffffff;
        padding: 0.6rem 0.8rem;
        border-radius: 12px;
        border: 1px solid #f1f5f9;
    }

    /* 8. تحسين تنبيهات الإشعارات (st.info, st.success, st.error, st.warning) */
    .stAlert {
        border-radius: 12px !important;
        border: none !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04) !important;
    }

    /* 9. تخصيص شريط التقدم (st.progress) */
    div[data-testid="stProgress"] > div > div > div > div {
        background-image: linear-gradient(90deg, #2563eb 0%, #3b82f6 100%) !important;
        border-radius: 10px !important;
    }
    
</style>
""", unsafe_allow_html=True)    

API_BASE_URL = "http://localhost:8000"

# 2️⃣ حارس الصفحة والتحقق من الصلاحيات (يمنع الـ Redirect اللانهائي)
if "authenticated" not in st.session_state or not st.session_state["authenticated"]:
    st.warning("⚠️ يرجى تسجيل الدخول أولاً للوصول إلى هذه الصفحة.")
    st.switch_page("login.py")
    st.stop()

if st.session_state.get("role") not in ["recruiter", "company"]:
    st.error("❌ عذراً، هذه اللوحة مخصصة لمسؤولي التوظيف أو مسؤول الشركة فقط!")
    st.switch_page("login.py")
    st.stop()

# 3️⃣ استعلام بيانات الشركة مع التخزين الجلسي
st.title("🖥️ لوحة تحكم مسؤول التوظيف الذكي")
st.markdown(f"مرحباً بك مجدداً يا {st.session_state.get('username', 'المسؤول')}")
company_id = st.session_state.get("company_id")

if not company_id and st.session_state.get("user_id"):
    try:
        resp = requests.get(f"{API_BASE_URL}/companies/by-user/{st.session_state.get('user_id')}", timeout=5)
        if resp.status_code == 200:
            company_data = resp.json()
            company_id = company_data.get("company_id")
            st.session_state["company_id"] = company_id
            st.session_state["company_name"] = company_data.get("name") or st.session_state.get("company_name")
            st.session_state["company_logo"] = company_data.get("logo_url") or st.session_state.get("company_logo")
    except Exception:
        pass

if not company_id:
    st.warning("⚠️ لم يتم تحديد هوية الشركة المرتبطة بحسابك. تأكد من تسجيل الدخول عبر حساب موظف مرتبط بشركة.")

# زر تسجيل الخروج في الشريط الجانبي
with st.sidebar:
    if st.button("🚪 تسجيل الخروج", key="logout_hr", width="stretch"):
        st.session_state.clear()
        st.switch_page("login.py")

# ======================== ⚡ تحسين جلب البيانات والتخزين المؤقت ========================
@st.cache_data(ttl=60)
def fetch_applicants_cached(c_id):
    """جلب طلبات التقديم مع تخزين مؤقت لمدة 60 ثانية لتسريع الأداء."""
    params = {"company_id": c_id} if c_id else {}
    try:
        response = requests.get(
            f"{API_BASE_URL}/applications/hr/list",
            params=params,
            timeout=10,
        )
        if response.status_code == 200:
            data = response.json()
            return data if isinstance(data, list) else []
    except Exception:
        pass
    return []


# ======================== شريط التنقل الرئيسي ========================
if "hr_section" not in st.session_state:
    st.session_state["hr_section"] = "create_job"

st.markdown("""
<style>
.hr-nav-title {
    font-size: 1.05rem;
    font-weight: 700;
    margin-bottom: 0.45rem;
}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hr-nav-title">📌 أقسام لوحة مسؤول التوظيف</div>', unsafe_allow_html=True)

nav_cols = st.columns(4)
nav_items = [
    ("create_job", "➕ إنشاء وظيفة جديدة"),
    ("analysis", "📊 تحليل المتقدمين"),
    ("review", "🚩 لوحة المراجعة"),
    ("interviews", "📅 لوحة المقابلات"),
]
for col, (section_key, label) in zip(nav_cols, nav_items):
    with col:
        if st.button(
            label,
            key=f"nav_{section_key}",
            width="stretch",
            type="primary" if st.session_state["hr_section"] == section_key else "secondary",
        ):
            st.session_state["hr_section"] = section_key
            st.rerun()

st.markdown("---")


# ======================== أدوات مساعدة للواجهة ========================
def _as_percent(value):
    """تحويل قيمة النتيجة إلى نسبة مئوية للعرض."""
    try:
        value = float(value)
        return value * 100 if 0 <= value <= 1 else value
    except (TypeError, ValueError):
        return 0.0


def render_explainable_ai(app, key_prefix):
    """عرض نتيجة Explainable AI خفيفة وبسريعة بدون حسابات معقدة في الواجهة."""
    match_result = app.get("match_result") or app.get("match_details") or app
    xai = match_result.get("explainable_ai") if isinstance(match_result, dict) else None
    breakdown = match_result.get("breakdown") if isinstance(match_result, dict) else None
    applied_weights = match_result.get("applied_weights") if isinstance(match_result, dict) else None

    if not xai and not breakdown:
        st.warning("ℹ️ نتيجة المطابقة التفصيلية غير متوفرة لهذا المتقدم.")
        return

    recruiter_view = (xai or {}).get("recruiter_view", {}) if isinstance(xai, dict) else {}
    score_contributions = recruiter_view.get("score_contributions", {}) if isinstance(recruiter_view, dict) else {}
    skills_summary = recruiter_view.get("skills_summary", {}) if isinstance(recruiter_view, dict) else {}

    final_rank = recruiter_view.get("final_rank") if recruiter_view else match_result.get("final_rank")
    if final_rank is None:
        final_rank = app.get("match_score", 0)

    st.markdown("### 🧠 Explainable AI — تفسير نتيجة المطابقة")
    st.metric("النتيجة النهائية", f"{_as_percent(final_rank):.2f}%")

    st.markdown("#### مساهمة كل معيار في النتيجة")
    contribution_labels = {
        "skills_points": "المهارات",
        "semantic_points": "التشابه الدلالي",
        "experience_points": "الخبرة",
        "education_points": "التعليم",
        "certification_points": "الشهادات",
        "language_points": "اللغات",
    }

    contribution_data = {}
    for key, label in contribution_labels.items():
        if key in score_contributions:
            contribution_data[label] = float(score_contributions[key])
        elif isinstance(breakdown, dict):
            fallback_key = {
                "المهارات": "skills_score",
                "التشابه الدلالي": "semantic_score",
                "الخبرة": "experience_score",
                "التعليم": "education_score",
                "الشهادات": "certification_score",
                "اللغات": "language_score",
            }[label]
            if fallback_key in breakdown:
                contribution_data[label] = float(breakdown[fallback_key])

    if contribution_data:
        for label, value in contribution_data.items():
            st.progress(min(max(value / 100, 0.0), 1.0), text=f"{label}: {value:.2f} نقطة")

    # تفاصيل المهارات
    matched = skills_summary.get("matched", []) if isinstance(skills_summary, dict) else []
    missing = skills_summary.get("missing", []) if isinstance(skills_summary, dict) else []

    if isinstance(breakdown, dict):
        matched = matched or match_result.get("matched_skills", [])
        missing = missing or match_result.get("missing_skills", [])

    col_match, col_missing = st.columns(2)
    with col_match:
        st.markdown("**✅ المهارات المتطابقة**")
        if matched:
            for skill in matched:
                st.success(str(skill))
        else:
            st.info("لا توجد مهارات متطابقة مسجلة.")
    with col_missing:
        st.markdown("**❌ المهارات الناقصة**")
        if missing:
            for skill in missing:
                st.error(str(skill))
        else:
            st.success("لا توجد مهارات ناقصة مسجلة.")


# ======================== 1) إنشاء وظيفة جديدة ========================
if st.session_state["hr_section"] == "create_job":
    st.header("➕ إنشاء وظيفة جديدة")
    st.info("أنشئ الوظيفة وحدد معايير المطابقة والأوزان الستة قبل نشرها.")

    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.subheader("📝 تفاصيل الوظيفة")
        job_title = st.text_input("المسمى الوظيفي:", key="job_title_input_unique")
        job_desc = st.text_area("الوصف الوظيفي والمسؤوليات:", height=120, key="job_desc_input_unique")

        st.markdown("---")
        st.subheader("📋 المتطلبات")
        skills_input = st.text_area("المهارات المطلوبة (مفصولة بفواصل):", "Python, SQL, Machine Learning, Agile", key="skills_input_unique")
        required_skills = [s.strip() for s in skills_input.split(",") if s.strip()]

        required_experience = st.number_input("سنوات الخبرة المطلوبة:", 0, 20, 3, key="req_exp_unique")
        education_required = st.selectbox("المؤهل المطلوب:", ["بكالوريوس", "ماجستير", "دكتوراه"], key="edu_req_unique")

        required_certs_input = st.text_area("الشهادات المطلوبة (مفصولة بفواصل):", "", key="required_certs_input", placeholder="AWS Certified, PMP")
        required_certs = [s.strip() for s in required_certs_input.split(",") if s.strip()]

        required_langs_input = st.text_area("اللغات المطلوبة (مفصولة بفواصل):", "", key="required_langs_input", placeholder="Arabic, English")
        required_langs = [s.strip() for s in required_langs_input.split(",") if s.strip()]

    with col_right:
        st.subheader("⚖️ الأوزان الديناميكية للمطابقة")

        w_skills = st.slider("وزن المهارات (%)", 0, 100, 35, key="w_skills_unique")
        w_semantic = st.slider("وزن التشابه الدلالي (%)", 0, 100, 20, key="w_semantic_unique")
        w_experience = st.slider("وزن الخبرات (%)", 0, 100, 20, key="w_exp_unique")
        w_education = st.slider("وزن التعليم (%)", 0, 100, 10, key="w_edu_unique")
        w_certifications = st.slider("وزن الشهادات (%)", 0, 100, 10, key="w_cert_unique")
        w_languages = st.slider("وزن اللغات (%)", 0, 100, 5, key="w_lang_unique")

        total = w_skills + w_semantic + w_experience + w_education + w_certifications + w_languages

        weights_valid = total == 100
        if weights_valid:
            st.success(f"✅ مجموع الأوزان: {total}%")
        else:
            st.error(f"⚠️ مجموع الأوزان: {total}% — يجب أن يكون 100%")

        st.markdown("---")
        if st.button("🚀 اعتماد ونشر الوظيفة في النظام", width="stretch", key="publish_job_btn_unique", type="primary"):
            if not weights_valid:
                st.error("❌ لا يمكن نشر الوظيفة، يرجى ضبط مجموع الأوزان ليكون 100% أولاً.")
            elif not job_title.strip():
                st.error("❌ يرجى كتابة المسمى الوظيفي.")
            elif not company_id:
                st.error("⚠️ لا يمكن إنشاء وظيفة بدون ربط شركة.")
            else:
                payload = {
                    "title": job_title,
                    "description": job_desc,
                    "required_skills": required_skills,
                    "required_experience": required_experience,
                    "required_degree": education_required,
                    "required_certs": required_certs,
                    "required_langs": required_langs,
                    "weights": {
                        "skills": w_skills / 100,
                        "semantic": w_semantic / 100,
                        "experience": w_experience / 100,
                        "education": w_education / 100,
                        "certifications": w_certifications / 100,
                        "languages": w_languages / 100,
                    },
                    "company_id": company_id,
                }

                try:
                    res = requests.post(f"{API_BASE_URL}/jobs/create", json=payload, timeout=10)
                    if res.status_code in [200, 201]:
                        data = res.json()
                        st.success(f"🎉 تم حفظ ونشر وظيفة '{job_title}' بنجاح!")
                        fetch_applicants_cached.clear()  # تنظيف الكاش عند إضافة وظيفة جديدة
                    else:
                        st.error(f"❌ خطأ السيرفر الخلفي ({res.status_code}): {res.text}")
                except Exception as e:
                    st.error(f"❌ تعذر الاتصال بالسيرفر: {e}")


# ======================== 2) تحليل المتقدمين ========================
elif st.session_state["hr_section"] == "analysis":
    st.header("📊 تحليل المتقدمين")
    st.info("اختر الوظيفة لعرض المتقدمين عليها مرتبين حسب نسبة المطابقة.")

    if st.button("🔄 تحديث قائمة البيانات", width="stretch"):
        fetch_applicants_cached.clear()
        st.rerun()

    try:
        applicants_list = fetch_applicants_cached(company_id)

        if not applicants_list:
            st.info("🎯 لا يوجد متقدمون مسجلون في قاعدة البيانات حالياً.")
        else:
            all_jobs = list(set([app.get("job_title", "غير محدد") for app in applicants_list if app.get("job_title")]))
            
            if not all_jobs:
                st.warning("⚠️ لا توجد وظائف مرتبطة بالمتقدمين حالياً.")
            else:
                selected_job = st.selectbox("📌 اختر الوظيفة لعرض المتقدمين عليها:", options=all_jobs, key="selected_job_filter")

                filtered_applicants = [app for app in applicants_list if app.get("job_title") == selected_job]

                st.markdown(f"### 👥 المتقدمون على وظيفة: **{selected_job}** ({len(filtered_applicants)} متقدم)")

                df = pd.DataFrame(filtered_applicants)
                if "match_score" in df.columns:
                    df = df.sort_values(by="match_score", ascending=False)

                display_columns = [c for c in ["applicant_name", "applicant_email", "match_score", "status"] if c in df.columns]

                st.dataframe(
                    df[display_columns],
                    column_config={
                        "applicant_name": "اسم المتقدم",
                        "applicant_email": "البريد الإلكتروني",
                        "match_score": "نسبة مطابقة AI",
                        "status": "الحالة",
                    },
                    width="stretch",
                    hide_index=True,
                )

                st.markdown("---")
                st.subheader("🔍 مراجعة المتقدم وتفسير نتيجة المطابقة")

                for idx, app in df.iterrows():
                    app_id = app.get("application_id") or app.get("id") or idx
                    match_score = app.get("match_score", 0)

                    with st.expander(f"👤 {app.get('applicant_name', 'غير معروف')} — نسبة المطابقة: ({match_score}%)"):
                        st.write(f"📧 **البريد الإلكتروني:** {app.get('applicant_email', '-')}")
                        st.write(f"📁 **مسار الملف:** `{app.get('cv_path', '-')}`")

                        st.markdown("---")
                        render_explainable_ai(app.to_dict(), f"analysis_{app_id}")

                        st.markdown("---")
                        col1, col2, col3 = st.columns(3)

                        with col1:
                            if st.button("✅ قبول مبدئي", key=f"hr_accept_{app_id}", width="stretch"):
                                requests.put(f"{API_BASE_URL}/applications/{app_id}/status", json={"status": "accepted"}, timeout=5)
                                fetch_applicants_cached.clear()
                                st.rerun()

                        with col2:
                            if st.button("❌ رفض الطلب", key=f"hr_reject_{app_id}", width="stretch"):
                                requests.put(f"{API_BASE_URL}/applications/{app_id}/status", json={"status": "rejected"}, timeout=5)
                                fetch_applicants_cached.clear()
                                st.rerun()

                        with col3:
                            if st.button("📅 جدولة مقابلة", key=f"hr_meet_{app_id}", width="stretch"):
                                requests.put(f"{API_BASE_URL}/applications/{app_id}/status", json={"status": "interview"}, timeout=5)
                                fetch_applicants_cached.clear()
                                st.rerun()

    except Exception as e:
        st.error(f"❌ تعذر الاتصال بالسيرفر لجلب المتقدمين: {e}")


# ======================== 3) لوحة المراجعة (تسريع التحميل) ========================
elif st.session_state["hr_section"] == "review":
    st.header("🚩 لوحة المراجعة الفنية")
    st.info("هنا تظهر تلقائياً الحالات التي حصلت على نسبة مطابقة منخفضة أو رفعها النظام للمراجعة.")

    try:
        if not company_id:
            st.warning("⚠️ لم يتم تحديد هوية الشركة لعرض حالات المراجعة.")
            flagged_apps = []
        else:
            res_flagged = requests.get(f"{API_BASE_URL}/applications/flagged", params={"company_id": company_id}, timeout=8)
            flagged_apps = res_flagged.json() if res_flagged.status_code == 200 else []
            if isinstance(flagged_apps, dict):
                flagged_apps = flagged_apps.get("data", flagged_apps.get("applications", []))

        if not flagged_apps:
            st.success("🎉 لا توجد حالات معلقة تحتاج إلى فحص يدوي حالياً.")
        else:
            st.markdown("### 📋 الحالات المعلقة التي تحتاج إلى فحص يدوي")

            for idx, f_app in enumerate(flagged_apps):
                if isinstance(f_app, str):
                    try:
                        f_app = json.loads(f_app)
                    except Exception:
                        continue

                record_id = f_app.get("id") or f_app.get("application_id") or idx
                app_id = f_app.get("application_id") or f_app.get("id")
                
                applicant_name = f_app.get("candidate_name") or f_app.get("applicant_name") or "مرشح"
                job_title = f_app.get("job_title") or f_app.get("title") or "غير محدد"
                match_score = f_app.get("match_score") or f_app.get("final_score") or 0

                with st.expander(f"🚩 {applicant_name} — {job_title} ({match_score}%)"):
                    st.error(f"⚠️ **سبب الرفع للمراجعة:** {f_app.get('flag_reason', 'غير محدد')}")

                    render_explainable_ai(f_app, f"review_{record_id}")

                    st.markdown("---")
                    st.subheader("📄 مراجعة وثائق المتقدم")

                    # ⚡ إصلاح مهم جداً: التحميل عند الطلب فقط بدلاً من تنزيل كل الملفات أثناء رندر الصفحة!
                    if st.button("📥 طلب ورابط تحميل ملف السيرة الذاتية", key=f"fetch_cv_btn_{record_id}"):
                        cv_download_url = f_app.get("cv_download_url") or f"/applications/{app_id}/download-cv"
                        full_download_url = f"{API_BASE_URL}{cv_download_url}" if not cv_download_url.startswith("http") else cv_download_url
                        try:
                            res_cv = requests.get(full_download_url, timeout=10)
                            if res_cv.status_code == 200 and res_cv.content:
                                st.download_button(
                                    label="💾 تأكيد تنزيل الملف الآن",
                                    data=res_cv.content,
                                    file_name=f"CV_{app_id}_{applicant_name}.pdf",
                                    mime="application/pdf",
                                    key=f"dl_confirm_{record_id}"
                                )
                            else:
                                st.warning("⚠️ الملف غير متوفر على السيرفر.")
                        except Exception as cv_err:
                            st.warning(f"⚠️ يتعذر جلب الملف: {cv_err}")

                    st.markdown("---")
                    col_acc, col_rej = st.columns(2)
                    with col_acc:
                        if st.button("✅ قبول يدوي وتجاوز النسبة", key=f"manual_acc_{record_id}", width="stretch"):
                            requests.put(f"{API_BASE_URL}/applications/{app_id}/status", json={"status": "accepted"}, timeout=5)
                            fetch_applicants_cached.clear()
                            st.rerun()

                    with col_rej:
                        if st.button("❌ تأكيد الاستبعاد والرفض", key=f"manual_rej_{record_id}", width="stretch"):
                            requests.put(f"{API_BASE_URL}/applications/{app_id}/status", json={"status": "rejected"}, timeout=5)
                            fetch_applicants_cached.clear()
                            st.rerun()

    except Exception as e:
        st.error(f"❌ تعذر الاتصال بالسيرفر: {e}")


# ======================== 4) لوحة المقابلات ========================
elif st.session_state["hr_section"] == "interviews":
    st.header("📅 لوحة المقابلات")
    st.info("قم بتحديد المتقدم وتفاصيل موعد ومكان المقابلة.")

    col_schedule, col_scheduled_list = st.columns(2)
    apps_options = fetch_applicants_cached(company_id)

    with col_schedule:
        st.subheader("🛠️ جدولة مقابلة")

        if not apps_options:
            st.warning("⚠️ لا يوجد متقدمون في قاعدة البيانات حالياً.")
        else:
            app_dict = {
                f"{a.get('applicant_name', 'غير معروف')} - {a.get('job_title', 'غير محدد')}": a
                for a in apps_options
            }

            selected_option = st.selectbox("اختر المتقدم والوظيفة:", list(app_dict.keys()), key="hr_select_app_final")
            chosen_app = app_dict[selected_option]

            interview_type = st.selectbox("نوع المقابلة:", ["أونلاين", "حضوري"], key="inter_type_select")
            location_or_link = st.text_input("الرابط أو المكان:", key="inter_link_input")
            inter_date = st.date_input("تاريخ المقابلة:", key="inter_date_input")
            inter_time = st.time_input("ساعة المقابلة:", key="inter_time_input")

            if st.button("📩 اعتماد وحفظ موعد المقابلة بشكل رسمي", key="send_official_invite_btn", type="primary", width="stretch"):
                payload_interview = {
                    "application_id": chosen_app["application_id"],
                    "interview_type": interview_type,
                    "interview_date": str(inter_date),
                    "interview_time": str(inter_time),
                    "location_or_link": location_or_link,
                }
                try:
                    res_save = requests.post(f"{API_BASE_URL}/applications/schedule-interview", data=payload_interview, timeout=10)
                    if res_save.status_code == 200:
                        st.success("🎉 تم حفظ المقابلة وإرسال التفاصيل!")
                        fetch_applicants_cached.clear()
                        st.balloons()
                except Exception as e:
                    st.error(f"❌ فشل الحفظ: {e}")

    with col_scheduled_list:
        st.subheader("📋 المقابلات المجدولة حالياً")
        if apps_options:
            found_scheduled = False
            for a in apps_options:
                flag_reason = str(a.get("flag_reason", ""))
                if "بتاريخ" in flag_reason:
                    found_scheduled = True
                    st.success(f"👤 {a.get('applicant_name', 'غير معروف')} | {a.get('job_title', 'غير محدد')}\n\n{flag_reason}")

            if not found_scheduled:
                st.info("لا توجد مقابلات مجدولة حالياً.")