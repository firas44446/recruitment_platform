import streamlit as st
import requests
import time

# 1️⃣ إعدادات صفحة الدخول
st.set_page_config(page_title="بوابة الوصول | المنصة", page_icon="🔐", layout="centered")

# ============================================================
# 🎨 التصميم الاحترافي — الحفاظ على كامل منطق النظام كما هو
# ============================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap');

:root {
    --primary: #2563EB;
    --primary-dark: #1E3A8A;
    --secondary: #0F172A;
    --accent: #06B6D4;
    --surface: rgba(255,255,255,.94);
    --border: rgba(148,163,184,.22);
    --muted: #64748B;
}

html, body, [class*="css"] {
    font-family: 'Cairo', sans-serif !important;
}

@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap');

/* الخلفية المائية المتدرجة والشفافة */
.stApp {
    background: 
        radial-gradient(circle at 15% 20%, rgba(56, 189, 248, 0.22), transparent 40%),
        radial-gradient(circle at 85% 80%, rgba(99, 102, 241, 0.18), transparent 45%),
        linear-gradient(135deg, rgba(240, 249, 255, 0.88) 0%, rgba(224, 242, 254, 0.88) 50%, rgba(240, 249, 255, 0.88) 100%) !important;
    background-attachment: fixed !important;
}

/* باقي التنسيقات الخفيفة للجداول والكروت لتعزيز التأثير الزجاجي */
div[data-testid="stForm"] {
    background: rgba(255, 255, 255, 0.75) !important;
    backdrop-filter: blur(16px) !important;
    -webkit-backdrop-filter: blur(16px) !important;
    border: 1px solid rgba(255, 255, 255, 0.5) !important;
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.06) !important;
}

.main .block-container {
    max-width: 820px;
    padding: 3rem 1.25rem 2.5rem;
}

/* Header */
.platform-header {
    text-align: center;
    margin-bottom: 2rem;
    animation: fadeIn .7s ease;
}

.platform-logo {
    width: 78px;
    height: 78px;
    margin: 0 auto 1rem;
    border-radius: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 2.2rem;
    background: linear-gradient(135deg, #2563EB, #06B6D4);
    box-shadow: 0 18px 40px rgba(37,99,235,.25);
}

.platform-title {
    color: #0F172A;
    font-size: clamp(1.65rem, 4vw, 2.35rem);
    font-weight: 800;
    margin: 0;
    letter-spacing: -.5px;
}

.platform-subtitle {
    color: #64748B;
    font-size: .98rem;
    margin-top: .55rem;
}

/* Tabs */
div[data-baseweb="tab-list"] {
    gap: .5rem;
    background: rgba(255,255,255,.72);
    border: 1px solid var(--border);
    padding: .45rem;
    border-radius: 18px;
    box-shadow: 0 12px 35px rgba(15,23,42,.06);
}

button[data-baseweb="tab"] {
    border-radius: 13px !important;
    font-weight: 700 !important;
    color: #64748B !important;
    transition: all .2s ease;
}

button[data-baseweb="tab"][aria-selected="true"] {
    background: linear-gradient(135deg, #2563EB, #1D4ED8) !important;
    color: white !important;
    box-shadow: 0 7px 18px rgba(37,99,235,.22);
}

/* Forms */
div[data-testid="stForm"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 24px;
    padding: 1.5rem 1.5rem 1.35rem;
    margin-top: 1rem;
    box-shadow: 0 22px 55px rgba(15,23,42,.08);
    backdrop-filter: blur(12px);
}

label {
    font-weight: 700 !important;
    color: #334155 !important;
}

input, textarea, [data-baseweb="select"] > div {
    border-radius: 13px !important;
}

input:focus {
    border-color: #2563EB !important;
    box-shadow: 0 0 0 3px rgba(37,99,235,.10) !important;
}

button[kind="primaryFormSubmit"] {
    border: 0 !important;
    border-radius: 13px !important;
    min-height: 48px !important;
    font-weight: 800 !important;
    background: linear-gradient(135deg, #2563EB, #1D4ED8) !important;
    box-shadow: 0 10px 22px rgba(37,99,235,.22);
    transition: transform .2s ease, box-shadow .2s ease;
}

button[kind="primaryFormSubmit"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 14px 28px rgba(37,99,235,.28);
}

/* Alerts */
div[data-testid="stAlert"] {
    border-radius: 14px !important;
}

/* Spinner / footer */
.platform-footer {
    text-align: center;
    color: #94A3B8;
    font-size: .78rem;
    margin-top: 2rem;
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

@media (max-width: 640px) {
    .main .block-container {
        padding: 1.5rem .75rem;
    }
    div[data-testid="stForm"] {
        padding: 1rem;
        border-radius: 19px;
    }
}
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

st.markdown("""
<div class="platform-header">
    <div class="platform-logo">💼</div>
    <h1 class="platform-title">مرحباً بك في منصة التوظيف الموحدة</h1>
    <div class="platform-subtitle">بوابتك الذكية للتواصل بين الكفاءات وفرص العمل</div>
</div>
""", unsafe_allow_html=True)


API_LOGIN_URL = "http://localhost:8000/auth/login"
API_REGISTER_URL = "http://localhost:8000/auth/register"

# 2️⃣ التحقق من التوجيه التلقائي مع ضبط معالجة الأدوار بدقة
if "authenticated" in st.session_state and st.session_state["authenticated"]:
    role = str(st.session_state.get("role", "")).lower().strip()
    
    if role == "applicant":
        st.switch_page("pages/applicant_portal.py")
    elif role == "company":
        st.switch_page("pages/company_dashboard.py")    
    elif role in ["recruiter", "hr"]:
        st.switch_page("pages/hr_dashboard.py")
    elif role == "admin":
        st.switch_page("pages/admin_panel.py")      

st.write("")

# 3️⃣ الألسنة (Tabs) للتبديل بين الدخول والتسجيل
tab_login, tab_register = st.tabs(["🔐 تسجيل الدخول", "📝 إنشاء حساب جديد"])

# --------------------------------------------------------
#  التبويب الأول: تسجيل الدخول 
# --------------------------------------------------------
with tab_login:
    with st.form("login_form"):
        email_input = st.text_input("البريد الإلكتروني", key="login_email")
        password_input = st.text_input("كلمة المرور", type="password", key="login_password")
        submitted_login = st.form_submit_button("دخول", width="stretch")

    if submitted_login:
        if not email_input or not password_input:
            st.warning("⚠️ يرجى إدخال البيانات كاملة.")
        else:
            st.session_state.clear()
            
            with st.spinner("جاري التحقق من بيانات الدخول..."):
                try:
                    login_payload = {
                        "username": email_input, 
                        "password": password_input
                    }
                    
                    response = requests.post(API_LOGIN_URL, data=login_payload)
                    
                    if response.status_code == 200:
                        user_data = response.json()
                        
                        actual_user_id = user_data.get("user_id") or user_data.get("id") or user_data.get("uid")
                        
                        # 💡 استخراج وتدقيق الدور الصريح
                        raw_role = user_data.get("role") or user_data.get("user_type") or ""
                        extracted_role = str(raw_role).lower().strip()

                        # 💡 تصحيح دور الشركة في حال إرجاع 'recruiter' لحساب الشركة الأساسي
                        if extracted_role != "company" and user_data.get("is_company_owner"):
                            extracted_role = "company"

                        st.session_state["authenticated"] = True
                        st.session_state["role"] = extracted_role
                        st.session_state["username"] = user_data.get("full_name") or user_data.get("username")
                        st.session_state["full_name"] = user_data.get("full_name") or user_data.get("username")
                        st.session_state["user_id"] = actual_user_id
                        st.session_state["email"] = email_input
                        
                        if user_data.get("company_id"):
                            st.session_state["company_id"] = user_data.get("company_id")
                        if user_data.get("company_logo"):
                            st.session_state["company_logo"] = user_data.get("company_logo")
                        
                        st.success(f"✅ مرحباً {st.session_state['full_name']}! جاري التوجيه...")
                        time.sleep(0.5)
                        st.rerun()
                        
                    elif response.status_code == 401:
                        st.error(f"❌ {response.json().get('detail', 'بيانات الدخول غير صحيحة')}")
                    elif response.status_code == 422:
                        fallback_resp = requests.post(API_LOGIN_URL, json=login_payload)
                        if fallback_resp.status_code == 200:
                            user_data = fallback_resp.json()
                            raw_role = user_data.get("role") or user_data.get("user_type") or ""
                            extracted_role = str(raw_role).lower().strip()
                            
                            if extracted_role != "company" and user_data.get("is_company_owner"):
                                extracted_role = "company"

                            st.session_state["authenticated"] = True
                            st.session_state["role"] = extracted_role
                            st.session_state["username"] = user_data.get("full_name") or user_data.get("username")
                            st.session_state["full_name"] = user_data.get("full_name") or user_data.get("username")
                            st.session_state["user_id"] = user_data.get("user_id") or user_data.get("id")
                            st.session_state["email"] = email_input
                            
                            if user_data.get("company_id"):
                                st.session_state["company_id"] = user_data.get("company_id")
                            if user_data.get("company_logo"):
                                st.session_state["company_logo"] = user_data.get("company_logo")
                                
                            st.success(f"✅ مرحباً {st.session_state['full_name']}!")
                            time.sleep(0.5)
                            st.rerun()
                        else:
                            st.error("❌ خطأ 422: السيرفر يرفض الصيغة. يرجى التثبت من الـ Endpoints في السيرفر الخلفي.")
                    else:
                        st.error(f"❌ خطأ من السيرفر (كود {response.status_code}): {response.text}")
                except Exception as e:
                    st.error(f"❌ تعذر الاتصال بالسيرفر الخلفي: {str(e)}")

# --------------------------------------------------------
#  التبويب الثاني: إنشاء حساب جديد
# --------------------------------------------------------
with tab_register:
    with st.form("register_form"):
        reg_username = st.text_input("الاسم الكامل", placeholder="مثال: محمد أحمد")
        reg_email = st.text_input("البريد الإلكتروني")
        reg_password = st.text_input("كلمة المرور", type="password")
        reg_role = st.selectbox("تسجيل كـ :", ["متقدم للحصول على وظيفة (Applicant)", "منشأة / شركة (Company)"])
        submitted_register = st.form_submit_button("إنشاء الحساب ودخول فوراً", width="stretch")
        
    if submitted_register:
        if not reg_username or not reg_email or not reg_password:
            st.warning("⚠️ جميع الحقول مطلوبة لإنشاء الحساب.")
        else:
            st.session_state.clear()
            
            role_value = "applicant" if "Applicant" in reg_role else "company"
            with st.spinner("جاري إنشاء الحساب فوراً..."):
                try:
                    register_payload = {
                        "full_name": reg_username,
                        "username": reg_username,
                        "email": reg_email, 
                        "password": reg_password, 
                        "user_type": role_value,
                        "role": role_value
                    }
                    response = requests.post(API_REGISTER_URL, json=register_payload)
                    
                    if response.status_code in [200, 201]:
                        data = response.json()
                        if data.get("user_id") or data.get("user_id") == 0 or data.get("access_token"):
                            st.session_state["authenticated"] = True
                            st.session_state["role"] = role_value
                            st.session_state["username"] = data.get("full_name") or reg_username
                            st.session_state["full_name"] = data.get("full_name") or reg_username
                            st.session_state["user_id"] = data.get("user_id")
                            st.session_state["email"] = data.get("email") or reg_email
                            
                            if data.get("company_id"):
                                st.session_state["company_id"] = data.get("company_id")
                            if data.get("company_logo"):
                                st.session_state["company_logo"] = data.get("company_logo")
                            if data.get("company_name"):
                                st.session_state["company_name"] = data.get("company_name")
                                
                            st.success("🎉 تم إنشاء الحساب وتسجيل الدخول تلقائياً!")
                            time.sleep(0.4)
                            st.rerun()
                        else:
                            st.success("🎉 تم إنشاء الحساب بنجاح! جاري تسجيل الدخول التلقائي...")
                            login_payload = {"username": reg_email, "password": reg_password}
                            login_resp = requests.post(API_LOGIN_URL, data=login_payload)
                            if login_resp.status_code == 200:
                                login_data = login_resp.json()
                                st.session_state["authenticated"] = True
                                st.session_state["role"] = role_value  # الاعتماد المباشر على اختيار المستخدم أثناء التسجيل
                                st.session_state["full_name"] = login_data.get("full_name") or reg_username
                                st.session_state["user_id"] = login_data.get("user_id")
                                st.session_state["email"] = reg_email
                                st.success("🎉 تم تسجيل الدخول بعد الإنشاء!")
                                time.sleep(0.4)
                                st.rerun()
                            else:
                                st.warning("⚠️ تم إنشاء الحساب بنجاح، لكن لم نتمكن من تسجيل الدخول تلقائياً. الرجاء تسجيل الدخول يدوياً.")
                    else:
                        try:
                            error_detail = response.json().get('detail', response.text)
                        except:
                            error_detail = response.text
                        st.error(f"❌ خطأ التسجيل (كود {response.status_code}): {error_detail}")
                        
                except Exception as e:
                    st.error(f"❌ تعذر الاتصال بالسيرفر الخلفي أثناء إنشاء الحساب: {str(e)}")

st.markdown("""
<div class="platform-footer">
    منصة توظيف ذكية • وصول آمن • تجربة احترافية
</div>
""", unsafe_allow_html=True)