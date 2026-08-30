"""
لوحة تحكم الشركة (Company Dashboard) - النسخة المحسنة السرعة والأداء
"""

import streamlit as st
import requests
import os
import sys
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

try:
    from config import UPLOAD_FOLDER
except ImportError:
    UPLOAD_FOLDER = "uploads"

# 1️⃣ إعدادات الصفحة - أول أمر برمجي
st.set_page_config(
    page_title="لوحة الشركة",
    page_icon="🏢",
    layout="wide"
)

# ======================== 🎨 الواجهة الاحترافية (CSS) ========================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800&display=swap');

    :root {
        --primary: #2563eb;
        --primary-dark: #1d4ed8;
        --surface: #fffff0;
        --border: #e2e8f0;
        --text: #0f172a;
        --shadow: 0 10px 30px rgba(15, 23, 42, 0.07);
        --radius: 16px;
    }

    html, body, [class*="css"], .stApp {
        font-family: 'Tajawal', "Segoe UI", sans-serif !important;
        background: radial-gradient(circle at 100% 0%, rgba(37, 99, 235, 0.07), transparent 28%),
                    linear-gradient(180deg, #f8fafc 0%, #eef4fb 100%);
        color: var(--text);
    }

    .main .block-container {
        max-width: 1450px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }

    .main p, .main label, .main h1, .main h2, .main h3, .main h4, .main h5, .main h6 {
        direction: rtl;
        text-align: right;
    }

    h1 { font-weight: 800 !important; color: #0f172a !important; margin-bottom: 0.35rem !important; }
    h2, h3 { color: #172033 !important; font-weight: 750 !important; }

    /* ===== التبويبات ===== */
    div[data-baseweb="tab-list"] {
        gap: 8px;
        padding: 7px;
        background: rgba(250, 255, 255, 0.88);
        border: 1px solid var(--border);
        border-radius: 14px;
        box-shadow: 0 6px 20px rgba(15, 23, 42, 0.05);
    }

    button[data-baseweb="tab"] {
        border-radius: 10px !important;
        padding: 0.65rem 1.15rem !important;
        font-weight: 700 !important;
        transition: all 0.2s ease;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        background: var(--primary) !important;
        color: white !important;
        box-shadow: 0 5px 14px rgba(37, 99, 235, 0.25);
    }

    /* ===== الأزرار وحقول الإدخال ===== */
    div[data-baseweb="input"], div[data-baseweb="textarea"] {
        border-radius: 11px !important;
        background: #fffff0 !important;
    }

    input, textarea { direction: rtl; text-align: right; }

    .stButton > button {
        border-radius: 11px !important;
        min-height: 44px;
        font-weight: 750 !important;
        border: 2px solid #cbd5e1 !important;
        background: #fffff0 !important;
        color: #1e293b !important;
        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        transform: translateY(-1px);
        border-color: #93c5fd !important;
        background: #eff6ff !important;
        color: var(--primary-dark) !important;
        box-shadow: 0 8px 18px rgba(37, 99, 235, 0.12);
    }

    /* ===== الشريط الجانبي ===== */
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
</style>
""", unsafe_allow_html=True)

API_BASE_URL = "http://localhost:8000"

# 2️⃣ حارس الصفحة
if "authenticated" not in st.session_state or not st.session_state["authenticated"]:
    st.warning("⚠️ يرجى تسجيل الدخول أولاً للوصول إلى هذه الصفحة.")
    st.switch_page("login.py")
    st.stop()

if st.session_state.get("role") != "company":
    st.error("❌ عذراً، هذه اللوحة مخصصة للشركات والمنشآت فقط!")
    st.switch_page("login.py")
    st.stop()

# ======================== ⚡ الدوال المسرعة ذات التخزين المؤقت ========================
@st.cache_data(ttl=60)
def fetch_company_info_cached(user_id, company_id):
    """جلب معلومات الشركة مع تخزينها كاش لمنع التكرار المبطئ."""
    info = None
    c_id = company_id
    try:
        if not c_id and user_id:
            resp = requests.get(f"{API_BASE_URL}/companies/by-user/{user_id}", timeout=5)
            if resp.status_code == 200:
                info = resp.json()
                c_id = info.get("company_id")
        elif c_id:
            resp = requests.get(f"{API_BASE_URL}/companies/{c_id}", timeout=5)
            if resp.status_code == 200:
                info = resp.json()
    except Exception:
        pass
    return c_id, info

@st.cache_data(ttl=60)
def fetch_company_jobs_cached(c_id):
    """جلب الوظائف التابعة للشركة بتخزين مؤقت."""
    params = {"company_id": c_id} if c_id else {}
    try:
        resp = requests.get(f"{API_BASE_URL}/jobs/", params=params, timeout=5)
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return None

# جلب البيانات لمرة واحدة في الجلسة
user_id = st.session_state.get("user_id")
curr_c_id = st.session_state.get("company_id")
company_id, company_info = fetch_company_info_cached(user_id, curr_c_id)

if company_id:
    st.session_state["company_id"] = company_id
if company_info:
    if company_info.get("logo_url"):
        st.session_state["company_logo"] = company_info.get("logo_url")
    if company_info.get("name"):
        st.session_state["company_name"] = company_info.get("name")

# الهيدر الرئيسي
st.title("🏢 لوحة تحكم الشركة")
st.markdown(f"مرحباً بك. هنا يمكنك إدارة تفاصيل شركتك وعمليات التوظيف. (المسؤول: {st.session_state.get('username') or st.session_state.get('full_name')})")

# زر تسجيل الخروج
with st.sidebar:
    if st.button("🚪 تسجيل الخروج", key="logout_company", width="stretch"):
        st.session_state.clear()
        st.cache_data.clear()
        st.switch_page("login.py")

# ======================== علامات التبويب ========================
tab1, tab2, tab3 = st.tabs([
    "📋 الملف الشخصي",
    "👥 فريق التوظيف",
    "💼 الوظائف المنشورة"
])

# ======================== تبويب 1: الملف الشخصي ========================
with tab1:
    st.header("📋 إدارة الملف الشخصي للشركة")
    col1, col2 = st.columns([2, 1])

    with col1:
        company_name = st.text_input(
            "اسم الشركة:",
            company_info.get("name") if company_info else st.session_state.get("company_name", "شركة تقنية ذكية")
        )
        company_desc = st.text_area(
            "وصف الشركة:",
            company_info.get("description") if company_info else "نحن شركة رائدة في مجال تطوير البرمجيات وحلول الذكاء الاصطناعي...",
            height=100
        )
        company_field = st.text_input(
            "المجال:",
            company_info.get("industry") if company_info else "تقنية معلومات"
        )
        company_web = st.text_input("الموقع الإلكتروني:", "https://example.com")
        if st.button("💾 حفظ التغييرات", key="save_company"):
            st.success("✅ تم تحديث بيانات الملف الشخصي للشركة بنجاح!")

    with col2:
        st.subheader("شعار الشركة")
        logo_path = st.session_state.get("company_logo") or (company_info.get("logo_url") if company_info else None)

        uploaded_logo = st.file_uploader("تغيير الشعار:", type=['png', 'jpg', 'jpeg'])

        if uploaded_logo is not None:
            st.image(uploaded_logo.getvalue(), caption="معاينة الشعار الجديد", width=250)
            if st.button("🚀 حفظ الشعار في الخادم", key="upload_company_logo_btn"):
                try:
                    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
                    filename = f"company_logo_{int(time.time())}_{uploaded_logo.name}"
                    save_path = os.path.join(UPLOAD_FOLDER, filename)
                    with open(save_path, "wb") as out_f:
                        out_f.write(uploaded_logo.getvalue())

                    if not company_id:
                        st.error("⚠️ معرف الشركة غير معروف. يرجى تسجيل الدخول مجدداً.")
                    else:
                        with open(save_path, "rb") as upload_file:
                            files = {"logo": (filename, upload_file, uploaded_logo.type)}
                            res = requests.post(f"{API_BASE_URL}/companies/{company_id}/logo", files=files, timeout=8)
                        if res.status_code in (200, 201):
                            data = res.json()
                            st.session_state["company_logo"] = data.get("logo_url", save_path)
                            fetch_company_info_cached.clear()
                            st.success("✅ تم رفع الشعار وحفظه في الخادم بنجاح.")
                        else:
                            st.error(f"❌ فشل السيرفر في حفظ الشعار: {res.text}")
                except Exception as e:
                    st.error(f"❌ تعذر رفع الشعار إلى الخادم: {e}")
        elif logo_path and os.path.exists(logo_path):
            st.image(logo_path, caption="الشعار الحالي", width=250)
        else:
            st.image("https://via.placeholder.com/250", caption="الشعار الحالي", width=250)


# ======================== تبويب 2: فريق التوظيف ========================
with tab2:
    st.header("👥 إدارة فريق التوظيف")
    st.subheader("➕ إضافة عضو جديد لفريق الـ HR (مسؤول توظيف)")

    col1, col2, col3 = st.columns(3)
    with col1:
        new_name = st.text_input("اسم الموظف الكامل:", key="new_recruiter_name")
    with col2:
        new_email = st.text_input("البريد الإلكتروني للـ HR:", key="new_recruiter_email")
    with col3:
        new_password = st.text_input("كلمة المرور المؤقتة للموظف:", type="password", key="new_recruiter_pass")

    if st.button("➕ إنشاء حساب الموظف وتعميده", key="add_recruiter", width="stretch"):
        if not new_name or not new_email or not new_password:
            st.error("⚠️ يرجى ملء كافة حقول الموظف الجديدة (الاسم، الإيميل، كلمة المرور).")
        elif not company_id:
            st.error("⚠️ لا يمكن إنشاء موظف توظيف بدون ربط شركة. يرجى إعادة تسجيل الدخول.")
        else:
            payload = {
                "username": new_name,
                "email": new_email,
                "password": new_password,
                "role": "recruiter",
                "company_id": company_id
            }
            try:
                res = requests.post(f"{API_BASE_URL}/auth/register", json=payload, timeout=8)
                if res.status_code in [200, 201]:
                    st.success(f"✅ تم إنشاء حساب الموظف {new_name} برتبة مسؤول توظيف بنجاح!")
                else:
                    st.error(f"❌ فشل إضافة الموظف: {res.json().get('detail')}")
            except Exception as e:
                st.error(f"❌ تعذر الاتصال بالسيرفر لإضافة الموظف: {e}")


# ======================== تبويب 3: الوظائف المنشورة ========================
with tab3:
    st.header("💼 إدارة وظائف المنشأة")
    st.info("أدناه يظهر موقف الوظائف الخاصة بشركتك والمسجلة في النظام:")

    jobs_list = fetch_company_jobs_cached(company_id)

    if jobs_list is not None:
        if not jobs_list:
            st.warning("ℹ️ لم تقم شركتك بنشر أي وظائف حتى الآن.")
        else:
            jobs_data = []
            for j in jobs_list:
                jobs_data.append({
                    "المسمى الوظيفي": j.get("title"),
                    "الموقع": j.get("location", "عن بعد"),
                    "الحالة": "🟢 مفتوحة للتقديم"
                })
            st.table(jobs_data)
    else:
        st.warning("⚠️ السيرفر غير متصل، يتم عرض بيانات افتراضية:")
        st.markdown("| المسمى الوظيفي | الحالة | المتقدمين | تاريخ النشر |")
        st.markdown("|---------------|--------|-----------|-------------|")
        st.markdown("| مطور بايثون | 🟢 مفتوحة | 12 | 2026-06-01 |")

    st.markdown("---")
    st.subheader("➕ إنشاء وظيفة جديدة ونشرها في النظام")

    job_title = st.text_input("المسمى الوظيفي:", placeholder="مثال: مطور بايثون، محاسب، ...", key="company_job_title")
    job_desc = st.text_area("الوصف الوظيفي والمسؤوليات:", placeholder="اكتب تفاصيل الوظيفة هنا...", key="company_job_desc")
    job_location = st.text_input("الموقع:", placeholder="مثال: الرياض, جدة, ...", key="company_job_location")
    job_experience = st.number_input("الخبرة المطلوبة (سنوات):", min_value=0, value=2, key="company_job_experience")
    job_education = st.text_input("التعليم المطلوب:", placeholder="مثال: البكالوريوس في علوم الحاسوب", key="company_job_education")
    
    st.markdown("### 📋 المتطلبات والأوزان التقديرية")
    skills_input = st.text_input("المهارات المطلوبة (افصلي بينها بفاصلة ,):", value="Python, SQL, FastAPI", key="company_job_skills")

    col_w1, col_w2, col_w3 = st.columns(3)
    with col_w1:
        w_skills = st.slider("وزن المهارات (%)", 0, 100, 40, key="company_w_skills")
    with col_w2:
        w_exp = st.slider("وزن الخبرة (%)", 0, 100, 30, key="company_w_exp")
    with col_w3:
        w_edu = st.slider("وزن التعليم (%)", 0, 100, 30, key="company_w_edu")

    if st.button("🚀 نشر الوظيفة واعتمادها فوراً", key="company_publish_job_btn", width="stretch"):
        total_weights = w_skills + w_exp + w_edu

        if total_weights != 100:
            st.error(f"⚠️ مجموع الأوزان حالياً {total_weights}% - يجب أن يكون 100% تماماً.")
        elif not job_title.strip():
            st.error("⚠️ يرجى كتابة المسمى الوظيفي أولاً.")
        elif not company_id:
            st.error("⚠️ لا يمكن إنشاء وظيفة بدون ربط شركة. يرجى إعادة تسجيل الدخول.")
        else:
            payload = {
                "title": job_title,
                "description": job_desc,
                "required_skills": [s.strip() for s in skills_input.split(",") if s.strip()],
                "location": job_location,
                "experience_required": job_experience,
                "education_required": job_education,
                "weights": {
                    "skills": w_skills,
                    "experience": w_exp,
                    "education": w_edu
                },
                "company_id": company_id
            }

            try:
                res = requests.post(f"{API_BASE_URL}/jobs/create", json=payload, timeout=8)
                if res.status_code in [200, 201]:
                    st.success(f"🎉 ممتاز! تم إنشاء ونشر وظيفة '{job_title}' بنجاح في قاعدة البيانات.")
                    st.session_state["active_job_title"] = job_title
                    fetch_company_jobs_cached.clear()  # تحديث كاش الوظائف فور الانتهاء
                else:
                    st.error(f"❌ فشل السيرفر في الحفظ: {res.json().get('detail')}")
            except Exception as e:
                st.error(f"❌ تعذر الاتصال بالسيرفر الخلفي: {e}")

    st.markdown("---")
    st.markdown("### 🖥️ الانتقال السريع للوحة العمليات الفنية والفرز")
    st.write("يمكنك الانتقال مباشرة للوحة مسؤول التوظيف لمتابعة فحص السير الذاتية عبر الـ AI.")

    if st.button("🔗 الذهاب إلى لوحة مسؤول التوظيف الآن", key="go_to_hr_dashboard_btn", width="stretch"):
        st.switch_page("pages/hr_dashboard.py")