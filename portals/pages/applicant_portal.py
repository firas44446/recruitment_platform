import streamlit as st
import requests

# 1️⃣ إعدادات الصفحة (يجب أن تكون أول أمر دائماً لعدم حدوث أخطاء)
st.set_page_config(
    page_title="بوابة المتقدم",
    page_icon="👤",
    layout="wide"
)

# 2️⃣ 🔐 حارس الصفحة والتحقق من الصلاحيات الرقمية لحساب المتقدم
if "authenticated" not in st.session_state or not st.session_state["authenticated"]:
    st.warning("⚠️ يرجى تسجيل الدخول أولاً للوصول إلى هذه الصفحة.")
    try:
        st.switch_page("login.py")
    except Exception:
        st.error("❌ يرجى تشغيل التطبيق من الصفحة الرئيسية login.py")
    st.stop()

if st.session_state.get("role") != "applicant":
    st.error("❌ عذراً، هذه اللوحة مخصصة للمتقدمين فقط!")
    try:
        st.switch_page("login.py")
    except Exception:
        st.error("❌ يرجى تشغيل التطبيق من الصفحة الرئيسية login.py")
    st.stop()

API_BASE_URL = "http://localhost:8000"
current_user_name = st.session_state.get("full_name", "المتقدم")


# 3.5️⃣ الهوية البصرية الاحترافية — تمت إضافتها دون إزالة أي من وظائف الصفحة الأصلية
st.markdown("""
<style>
    /* ===== Professional Applicant Portal Theme ===== */
    /* ===== الهوية العامة ===== */
    :root {
        --primary: #2563eb;
        --primary-dark: #1d4ed8;
        --surface: #ffffff;
        --surface-soft: #f8fafc;
        --border: #e2e8f0;
        --text: #0f172a;
        --muted: #64748b;
        --success: #16a34a;
        --danger: #dc2626;
        --shadow: 0 10px 30px rgba(15, 23, 42, 0.07);
        --radius: 16px;
    }

    /* ===== الصفحة ===== */
    .stApp {
        background:
            radial-gradient(circle at 100% 0%, rgba(37, 99, 235, 0.07), transparent 28%),
            linear-gradient(180deg, #f8fafc 0%, #eef4fb 100%);
        color: var(--text);
    }

    .main .block-container {
        max-width: 1450px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1450px;
    }

    [data-testid="stSidebar"] {
        border-left: 1px solid rgba(120, 120, 120, 0.15);
    }

    [data-testid="stMetric"] {
        background: linear-gradient(135deg, rgba(255,255,255,.98), rgba(246,248,252,.98));
        border: 1px solid rgba(80,90,110,.12);
        border-radius: 14px;
        padding: 14px 16px;
        box-shadow: 0 5px 18px rgba(20,30,50,.06);
    }

    .portal-hero {
        padding: 24px 28px;
        border-radius: 18px;
        background: linear-gradient(135deg, #172033 0%, #253a5f 100%);
        color: white;
        margin-bottom: 24px;
        box-shadow: 0 12px 30px rgba(15,23,42,.16);
    }

    .portal-hero h2 {
        margin: 0 0 7px 0;
        font-size: 28px;
        font-weight: 800;
    }

    .portal-hero p {
        margin: 0;
        color: rgba(255,255,255,.82);
        font-size: 15px;
    }

    .xai-card {
        border: 1px solid rgba(70,80,100,.14);
        border-radius: 16px;
        padding: 20px;
        margin: 10px 0 18px 0;
        background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
        box-shadow: 0 8px 24px rgba(15,23,42,.07);
    }

    .xai-title {
        font-size: 20px;
        font-weight: 800;
        margin-bottom: 4px;
        color: #172033;
    }

    .xai-subtitle {
        color: #64748b;
        font-size: 13px;
        margin-bottom: 18px;
    }

    .xai-score {
        font-size: 42px;
        line-height: 1;
        font-weight: 900;
        color: #172033;
    }

    .xai-label {
        color: #64748b;
        font-size: 12px;
        margin-top: 7px;
    }

    .xai-progress {
        height: 9px;
        border-radius: 99px;
        background: #e7ebf1;
        overflow: hidden;
        margin: 12px 0 5px 0;
    }

    .xai-progress > div {
        height: 100%;
        border-radius: 99px;
        background: linear-gradient(90deg, #304c72, #5b7fa8);
    }

    .xai-insight {
        padding: 13px 15px;
        border-radius: 12px;
        background: #f1f5f9;
        border-right: 4px solid #304c72;
        color: #263244;
        line-height: 1.8;
        margin-top: 10px;
    }

    .xai-good {
        background: #f0fdf4;
        border-right: 4px solid #16a34a;
    }

    .xai-warn {
        background: #fffbeb;
        border-right: 4px solid #d97706;
    }

    .xai-risk {
        background: #fef2f2;
        border-right: 4px solid #dc2626;
    }

    .xai-chip {
        display: inline-block;
        padding: 6px 10px;
        margin: 4px;
        border-radius: 999px;
        background: #eef2f7;
        color: #334155;
        border: 1px solid #dce3ec;
        font-size: 12px;
    }

    .xai-chip-good {
        background: #ecfdf3;
        color: #166534;
        border-color: #bbf7d0;
    }

    .xai-chip-warn {
        background: #fff7ed;
        color: #9a3412;
        border-color: #fed7aa;
    }

    .xai-section {
        font-size: 15px;
        font-weight: 800;
        color: #172033;
        margin: 18px 0 8px 0;
    }

    .xai-note {
        color: #64748b;
        font-size: 12px;
        line-height: 1.7;
    }

    .portal-section {
        margin-top: 12px;
        margin-bottom: 10px;
        font-weight: 800;
        color: #172033;
    }

    /* ===== الشريط الجانبي ===== */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #172554 100%);
        border-left: 1px solid rgba(255, 255, 255, 0.08);
    }

    section[data-testid="stSidebar"] * {
        color: #f8fafc;
    }

    section[data-testid="stSidebar"] .stButton > button {
        background: rgba(255, 255, 255, 0.08) !important;
        color: #ffffff !important;
        border: 1px solid rgba(255, 255, 255, 0.14) !important;
    }

    section[data-testid="stSidebar"] .stButton > button:hover {
        background: rgba(255, 255, 255, 0.16) !important;
        border-color: rgba(255, 255, 255, 0.30) !important;
        color: #ffffff !important;
    }

    /* ===== مؤشرات السلايدر ===== */
    div[data-testid="stSlider"] {
        padding: 0.35rem 0.4rem;
        border-radius: 12px;
    }

    /* ===== رفع الملفات والصور ===== */
    section[data-testid="stFileUploaderDropzone"] {
        border: 1.5px dashed #93c5fd !important;
        border-radius: 14px !important;
        background: #f8fbff !important;
    }

    /* ===== الأزرار ===== */
    .stButton > button {
        border-radius: 11px !important;
        min-height: 44px;
        font-weight: 750 !important;
        border: 1px solid #cbd5e1 !important;
        background: #ffffff !important;
        color: #1e293b !important;
        transition: transform 0.15s ease, box-shadow 0.15s ease,
                    background 0.15s ease, border-color 0.15s ease;
    }

    .stButton > button:hover {
        transform: translateY(-1px);
        border-color: #93c5fd !important;
        background: #eff6ff !important;
        color: var(--primary-dark) !important;
        box-shadow: 0 8px 18px rgba(37, 99, 235, 0.12);
    }

    .stButton > button:focus {
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.16) !important;
    }
</style>
""", unsafe_allow_html=True)


def _xai_percent(value):
    """تحويل الدرجة إلى نسبة مئوية مع دعم 0..1 و0..100."""
    try:
        v = float(value)
        if 0 < v <= 1:
            v *= 100
        return max(0.0, min(100.0, v))
    except (ValueError, TypeError):
        return 0.0


def _xai_list(value):
    """توحيد القوائم القادمة من الـ API دون تغيير البيانات الأصلية."""
    if value is None:
        return []
    if isinstance(value, list):
        return [str(x).strip() for x in value if str(x).strip()]
    if isinstance(value, str):
        return [x.strip() for x in value.split(",") if x.strip()]
    return [str(value).strip()] if str(value).strip() else []


def render_professional_xai(app, candidate_view=None, breakdown=None, compact=False):
    """
    لوحة تحليل XAI احترافية مضافة فوق العرض الأصلي.
    لا تغيّر أي قيمة قادمة من الـ API ولا تستبدل العرض القديم.
    """
    candidate_view = candidate_view or {}
    breakdown = breakdown or {}

    score = _xai_percent(
        candidate_view.get(
            "compatibility_score",
            app.get("match_score", breakdown.get("overall_score", 0))
        )
    )

    skills_score = _xai_percent(breakdown.get("skills_points", breakdown.get("skills_score", 0) ))
    experience_score = _xai_percent(breakdown.get("experience_points", breakdown.get("experience_score", 0) ))
    semantic_score = _xai_percent(breakdown.get("semantic_points", breakdown.get("semantic_score", 0) ))
    education_score = _xai_percent(breakdown.get("education_points", breakdown.get("education_score", 0) ))
    certification_score = _xai_percent(breakdown.get("certification_points", breakdown.get("certification_score", 0) ))
    language_score = _xai_percent(breakdown.get("language_points", breakdown.get("language_score", 0) ))

    matched = _xai_list(candidate_view.get("matched_skills", []))
    missing = _xai_list(
        candidate_view.get("skills_to_improve") or app.get("missing_skills", [])
    )
    status = candidate_view.get("match_status") or app.get("status") or "قيد المراجعة"
    recommendation = (
        candidate_view.get("recommendation_text")
        or app.get("notification_message")
        or app.get("flag_reason")
        or "لا توجد ملاحظة تفسيرية إضافية من النظام."
    )

    # مؤشرات تفسيرية مشتقة فقط من البيانات المعروضة، وليست قرار قبول/رفض جديداً.
    strengths = []
    improvement = []

    if skills_score >= 75:
        strengths.append("توافق جيد في المهارات")
    elif skills_score > 0:
        improvement.append("رفع مستوى توافق المهارات")

    if experience_score >= 75:
        strengths.append("خبرة مناسبة للوظيفة")
    elif experience_score > 0:
        improvement.append("تعزيز الخبرة المرتبطة بالدور")

    if semantic_score >= 75:
        strengths.append("تشابه دلالي قوي مع متطلبات الوظيفة")
    elif semantic_score > 0:
        improvement.append("زيادة مواءمة محتوى السيرة مع وصف الوظيفة")

    if education_score >= 75:
        strengths.append("المؤهل العلمي متوافق")
    if certification_score >= 75:
        strengths.append("الشهادات المهنية متوافقة")
    if language_score >= 75:
        strengths.append("المهارات اللغوية متوافقة")
    if matched:
        strengths.append(f"{len(matched)} مهارة متوافقة ظاهرة")
    if missing:
        improvement.append(f"{len(missing)} مهارة تحتاج إلى تطوير")

    if score >= 80:
        score_class = "xai-good"
        interpretation = "توافق مرتفع: ملف المتقدم قريب من متطلبات الوظيفة وفق المؤشرات المتاحة."
    elif score >= 60:
        score_class = "xai-warn"
        interpretation = "توافق متوسط: توجد نقاط قوة واضحة، مع وجود فجوات يمكن تحسينها."
    else:
        score_class = "xai-risk"
        interpretation = "توافق منخفض نسبياً: يفضّل مراجعة الفجوات قبل الاعتماد على النتيجة وحدها."

    title = "التحليل التفسيري الاحترافي — Explainable AI"
    subtitle = (
        "قراءة تحليلية للدرجة ومصادرها ونقاط القوة والفجوات. "
        "هذا العرض تفسيري ولا يستبدل قرار نظام التوظيف."
    )

    st.markdown(
        f"""
        <div class="xai-card">
            <div class="xai-title">{title}</div>
            <div class="xai-subtitle">{subtitle}</div>
            <div class="xai-score">{score:.1f}%</div>
            <div class="xai-label">درجة التوافق الإجمالية</div>
            <div class="xai-progress"><div style="width:{score:.1f}%"></div></div>
            <div class="xai-label">الحالة الحالية: <strong>{status}</strong></div>
        </div>
        """,
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("توافق المهارات", f"{skills_score:.1f}%")
    c2.metric("توافق الخبرة", f"{experience_score:.1f}%")
    c3.metric("الملاءمة الدلالية", f"{semantic_score:.1f}%")

    c4, c5, c6 = st.columns(3)
    c4.metric("المؤهل العلمي", f"{education_score:.1f}%")
    c5.metric("الشهادات", f"{certification_score:.1f}%")
    c6.metric("المهارات اللغوية", f"{language_score:.1f}%")

    st.markdown(
        f'<div class="xai-insight {score_class}"><strong>القراءة التحليلية:</strong> {interpretation}</div>',
        unsafe_allow_html=True
    )

    st.markdown('<div class="xai-section">كيف نفهم النتيجة؟</div>', unsafe_allow_html=True)

    # عرض بصري مبسط لمكونات الدرجة.
    components = [
        ("المهارات", skills_score),
        ("الخبرة", experience_score),
        ("الملاءمة الدلالية", semantic_score),
        ("المؤهل العلمي", education_score),
        ("الشهادات", certification_score),
        ("المهارات اللغوية", language_score)
    ]
    for label, value in components:
        st.markdown(
            f"""
            <div style="margin:8px 0;">
                <div style="display:flex;justify-content:space-between;font-size:13px;">
                    <span>{label}</span><strong>{value:.1f}%</strong>
                </div>
                <div class="xai-progress"><div style="width:{value:.1f}%"></div></div>
            </div>
            """,
            unsafe_allow_html=True
        )

    left, right = st.columns(2)

    with left:
        st.markdown('<div class="xai-section">نقاط القوة المكتشفة</div>', unsafe_allow_html=True)
        if strengths:
            chips = "".join(
                f'<span class="xai-chip xai-chip-good">{s}</span>' for s in strengths
            )
            st.markdown(chips, unsafe_allow_html=True)
        else:
            st.markdown(
                '<div class="xai-note">لا توجد مؤشرات قوة إضافية يمكن استنتاجها من البيانات الحالية.</div>',
                unsafe_allow_html=True
            )

    with right:
        st.markdown('<div class="xai-section">محاور التحسين</div>', unsafe_allow_html=True)
        if improvement:
            chips = "".join(
                f'<span class="xai-chip xai-chip-warn">{s}</span>' for s in improvement
            )
            st.markdown(chips, unsafe_allow_html=True)
        else:
            st.markdown(
                '<div class="xai-note">لا توجد فجوات إضافية محددة من البيانات الحالية.</div>',
                unsafe_allow_html=True
            )

    if matched or missing:
        st.markdown('<div class="xai-section">تحليل المهارات</div>', unsafe_allow_html=True)
        skill_cols = st.columns(2)

        with skill_cols[0]:
            st.markdown("**المهارات المتوافقة**")
            if matched:
                for item in matched:
                    st.markdown(f'<span class="xai-chip xai-chip-good">{item}</span>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="xai-note">لم تُرسل مهارات متوافقة في نتيجة الـ API.</div>', unsafe_allow_html=True)

        with skill_cols[1]:
            st.markdown("**المهارات التي تحتاج إلى تطوير**")
            if missing:
                for item in missing:
                    st.markdown(f'<span class="xai-chip xai-chip-warn">{item}</span>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="xai-note">لا توجد مهارات مفقودة مسجلة في النتيجة.</div>', unsafe_allow_html=True)

    st.markdown('<div class="xai-section">التفسير النهائي من محرك التحليل</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="xai-insight"><strong>توصية النظام:</strong> {recommendation}</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="xai-note" style="margin-top:12px;">'
        'ملاحظة منهجية: المؤشرات أعلاه تعكس البيانات التي أعادها الـ Backend فقط؛ '
        'لا يتم إنشاء قرار قبول أو رفض جديد داخل واجهة المتقدم.'
        '</div>',
        unsafe_allow_html=True
    )


# 3️⃣ 📌 الشريط الجانبي للتنقل الديناميكي
with st.sidebar:
    st.title(f"👤 مرحباً، {current_user_name}")
    st.info(f"📧 {st.session_state.get('email')}")
    st.markdown("---")
    st.markdown("### 📍 التنقل السريع")
    page = st.radio("اختر القسم:", [
        "الوظائف المتاحة",
        "طلباتي",
        "توصيات مهنية",
        "ملفي الشخصي"
    ])
    st.markdown("---")
    if st.button("🚪 تسجيل الخروج", width="stretch"):
        st.session_state.clear()
        try:
            st.switch_page("login.py")
        except Exception:
            st.error("❌ يرجى تشغيل التطبيق من الصفحة الرئيسية login.py")

# 4️⃣ 💻 المحتوى الرئيسي بناءً على القسم المختار

# ======================== ⚡ 1. دالة الـ Caching (توضع أعلى الكود أو فوق القسم مباشرة) ========================
@st.cache_data(ttl=60)  # يخزن القائمة لمدة 60 ثانية لتقليل الطلبات على السيرفر
def fetch_user_applied_ids(api_url: str, user_id: int):
    """جلب أرقام الوظائف التي قدم عليها المستخدم دفعة واحدة وتخزينها مؤقتاً"""
    try:
        res = requests.get(f"{api_url}/applications/user-applied-ids?user_id={user_id}")
        if res.status_code == 200:
            return set(res.json().get("applied_job_ids", []))
    except Exception:
        pass
    return set()


# ======================== قسم: الوظائف المتاحة الفعلي والمربوط بالـ API ========================
if page == "الوظائف المتاحة":
    st.markdown(f'<div class="portal-hero"><h2>بوابة الفرص الوظيفية</h2><p>مرحباً {current_user_name} — استكشف الوظائف المتاحة وتابع فرصك المهنية.</p></div>', unsafe_allow_html=True)
    st.title("💼 الوظائف المتاحة حالياً")
    st.markdown("هنا يتم جلب وعرض الوظائف العامة المتاحة في النظام مباشرة من قاعدة البيانات.")

    try:
        response = requests.get(f"{API_BASE_URL}/jobs/")
        if response.status_code == 200:
            jobs_list = response.json()
        else:
            jobs_list = []
            st.error("⚠️ تعذر جلب الوظائف من السيرفر الخلفي.")
    except Exception as e:
        jobs_list = []
        st.error(f"❌ فشل الاتصال بالسيرفر: {e}")

    if not jobs_list:
        st.info("🎯 لا توجد وظائف معروضة حالياً في النظام.")
    else:
        # ⚡ 2. جلب قائمة الوظائف المقدم عليها باستخدام دالة الـ Caching السريعة
        current_user_id = st.session_state.get("user_id") or st.session_state.get("id") or st.session_state.get("uid")
        submitted_job_ids = set()

        if current_user_id is not None:
            # استدعاء الدالة المخبأة (لن تنفذ طلب HTTP إلا مرة واحدة كل 60 ثانية)
            submitted_job_ids = fetch_user_applied_ids(API_BASE_URL, int(current_user_id))

        # ⚡ 3. الحلقة التكرارية لعرض الوظائف بدون إرسال أي طلبات HTTP داخلية
        for j in jobs_list:
            with st.container():
                st.markdown("---")
                col_info, col_action = st.columns([3, 1])
                
                with col_info:
                    st.subheader(f"📌 {j.get('title', 'مسمى غير معروف')}")
                    st.write(f"🏢 **الشركة:** {j.get('company_name', 'شركة التوظيف الافتراضية')} | 📍 **الموقع:** {j.get('location', 'عن بعد')}")
                    st.write(f"📝 **الوصف:** {j.get('description', 'لا يوجد وصف متاح هذه الوظيفة.')}")
                    
                    skills = j.get('skills', [])
                    if skills:
                        skills_text = ", ".join(skills) if isinstance(skills, list) else skills
                        st.markdown(f"🛠️ **المهارات المطلوبة:** `{skills_text}`")
                
                with col_action:
                    st.write("")
                    st.write("")
                    
                    current_job_id = j.get('id')
                    
                    # ⚡ فحص سريع ومباشر في الذاكرة (In-Memory Check) O(1)
                    has_submitted = current_job_id in submitted_job_ids

                    if has_submitted:
                        st.success("✅ تم التقديم مسبقاً!")
                    else:
                        if st.button("📨 تقديم الآن", key=f"apply_real_{current_job_id}", width="stretch"):
                            st.session_state["selected_job_id"] = current_job_id
                            st.session_state["selected_job_title"] = j.get('title')
                            st.session_state["selected_job_description"] = j.get('description', '')
                            st.success(f"✅ تم فتح طلب التقديم لوظيفة '{j.get('title')}'. يرجى رفع سيرتك الذاتية في تبويب 'ملفي الشخصي' لبدء فرز الـ AI!")

# ======================== قسم: حالة الطلبات المخصصة الديناميكي ========================
elif page == "طلباتي":
    st.markdown(f'<div class="portal-hero"><h2>لوحة متابعة الطلبات</h2><p>مرحباً {current_user_name} — تابع حالة طلباتك.</p></div>', unsafe_allow_html=True)
    st.title("📊 حالة طلباتي والمقابلات الحالية")
    st.info("هنا يمكنك متابعة حالة معالجة سيرتك الذاتية ومواعيد المقابلات المرسلة من مسؤولي التوظيف حياً.")
    
    current_user_id = st.session_state.get("user_id") or st.session_state.get("id") or st.session_state.get("uid")
    
    if not current_user_id:
        st.error("❌ عذراً، لم يتم العثور على هوية رقمية صالحة لجلسة العمل الحالية. يرجى تسجيل الخروج والدخول مجدداً.")
    else:
        with st.spinner("جاري جلب آخر تحديثات حالة الطلبات من السيرفر..."):
            try:
                response = requests.get(f"{API_BASE_URL}/applications/my-applications/{int(current_user_id)}")

                if response.status_code == 200:
                    my_apps = response.json()

                    if not my_apps:
                        st.info("🎯 لا توجد طلبات تقديم مسجلة لهذا الحساب حالياً.")
                    else:
                        st.markdown("### 🔔 صندوق الإشعارات العاجلة")
                        has_urgent_notification = False

                        for app in my_apps:
                            app_id = app.get('application_id') or app.get('id') or 0
                            job_title = app.get('job_title', 'وظيفة')
                            status = str(app.get('status') or '').lower()
                            
                            # 🌟 جلب النص من جميع الحقول المحتملة للرسائل الإشعارية
                            raw_msg = app.get('notification_message') or app.get('flag_reason') or app.get('message') or app.get('interview_notes') or ""
                            
                            # تنظيف النص وتفادي عرض النص الافتراضي للمراجعة إذا كانت الحالة قد تغيرت للمقابلة
                            is_default_review_msg = "تحت المراجعة" in raw_msg or "الفرز الذكي" in raw_msg

                            if "interview" in status or "مقابلة" in status:
                                has_urgent_notification = True
                                # إذا كان النص القادم هو نص المراجعة القديم، قم باستبداله بنص المقابلة الصريح
                                display_text = raw_msg if (raw_msg and not is_default_review_msg) else "🎉 تم اختيارك للمقابلة الشخصية! يرجى التواصل مع مسؤول التوظيف أو انتظار تفاصيل موعد المقابلة."
                                st.info(f"📅 **{job_title}:** {display_text}")

                            elif "accept" in status or "مقبول" in status:
                                has_urgent_notification = True
                                display_text = raw_msg if (raw_msg and not is_default_review_msg) else "🎉 تهانينا، تم قبول طلبك بنجاح!"
                                st.success(f"📌 **{job_title}:** {display_text}")

                            elif "reject" in status or "مرفوض" in status:
                                has_urgent_notification = True
                                display_text = raw_msg if (raw_msg and not is_default_review_msg) else "❌ نعتذر، لم يتم قبول الطلب لهذه الوظيفة."
                                st.error(f"📌 **{job_title}:** {display_text}")

                            elif raw_msg and not is_default_review_msg:
                                has_urgent_notification = True
                                st.warning(f"🔔 **{job_title}:** {raw_msg}")

                        if not has_urgent_notification:
                            st.warning("⏳ جميع طلباتك الحالية تحت الفرز الفني والتحليل الذكي بواسطة الـ AI والـ HR.")

                        st.markdown("---")
                        st.markdown("### 📋 قائمة طلباتك التفصيلية")
                        for app in my_apps:
                            with st.container():
                                col_job, col_status = st.columns([2, 1])

                                with col_job:
                                    st.subheader(f"💼 {app.get('job_title', 'وظيفة عامة')}")
                                    score = app.get('match_score', 0)
                                    st.markdown(f"🎯 **نسبة توافق الـ AI مع متطلبات الوظيفة:** `{score}%`")

                                with col_status:
                                    st.write("")
                                    st.write("")
                                    status = str(app.get('status') or '').lower()
                                    raw_msg = app.get('notification_message') or app.get('flag_reason') or ''
                                    is_default_review_msg = "تحت المراجعة" in raw_msg or "الفرز الذكي" in raw_msg

                                    if "accept" in status or "مقبول" in status:
                                        st.success(raw_msg if (raw_msg and not is_default_review_msg) else "🎉 تم القبول بنجاح")
                                    elif "reject" in status or "مرفوض" in status:
                                        st.error(raw_msg if (raw_msg and not is_default_review_msg) else "❌ نعتذر، تم الرفض")
                                    elif "interview" in status or "مقابلة" in status:
                                        st.info(raw_msg if (raw_msg and not is_default_review_msg) else "📅 تم تحديد مقابلة شخصية")
                                    else:
                                        st.warning(raw_msg if raw_msg else f"⏳ الحالة: {app.get('status', 'قيد المراجعة')}")
                                st.markdown("---")
                else:
                    st.error(f"❌ فشل السيرفر في جلب البيانات. رمز الاستجابة: {response.status_code}")
            except Exception as e:
                st.error(f"❌ حدث خطأ أثناء الاتصال بالسيرفر: {e}")
# ======================== قسم: التوصيات المهنية ========================
elif page == "توصيات مهنية":

    st.markdown(
        f'''
        <div class="portal-hero">
            <h2>المسار المهني الذكي</h2>
            <p>
                تحليل مهني مخصص مبني على نتائج المطابقة ومؤشرات التوافق
                لكل وظيفة تقدمت إليها.
            </p>
        </div>
        ''',
        unsafe_allow_html=True
    )

    st.title("💡 التوصيات المهنية والتحليل التفسيري")

    st.info(
        "يعرض هذا القسم تفسيراً واضحاً لنتيجة كل طلب، "
        "بما في ذلك مصادر الدرجة ونقاط القوة ومحاور التحسين والتوصية المهنية."
    )

    current_user_id = (
        st.session_state.get("user_id")
        or st.session_state.get("id")
        or st.session_state.get("uid")
    )

    if not current_user_id:

        st.warning(
            "⚠️ لا يمكن جلب التوصيات بدون هوية مستخدم صحيحة. "
            "يرجى تسجيل الخروج والدخول مرة أخرى."
        )

    else:

        try:

            response = requests.get(
                f"{API_BASE_URL}/applications/recommendations/{int(current_user_id)}"
            )

            if response.status_code == 200:

                rec_data = response.json()

                recommendations = rec_data.get(
                    "recommendations",
                    []
                )

                general = rec_data.get(
                    "general_recommendations",
                    []
                )

                # ==================================================
                # التوصيات العامة
                # ==================================================

                unique_general = list(
                    dict.fromkeys(
                        str(item).strip()
                        for item in general
                        if str(item).strip()
                    )
                )

                if unique_general:

                    st.markdown(
                        "### 📌 إرشادات مهنية عامة"
                    )

                    for item in unique_general:
                        st.markdown(
                            f"- {item}"
                        )

                # ==================================================
                # التوصيات الخاصة بكل وظيفة
                # ==================================================

                if recommendations:

                    st.markdown(
                        "### 🔍 التحليل المهني لكل طلب"
                    )

                    for rec in recommendations:

                        job_title = rec.get(
                            "job_title",
                            "وظيفة مرفوعة"
                        )

                        # ------------------------------------------
                        # Explainable AI
                        # ------------------------------------------

                        explainable_ai = rec.get(
                            "explainable_ai",
                            {}
                        )

                        cand_view = explainable_ai.get(
                            "candidate_view",
                            {}
                        )

                        # ------------------------------------------
                        # درجة التوافق
                        # ------------------------------------------

                        score_val = cand_view.get(
                            "compatibility_score",
                            rec.get("match_score", 0)
                        )

                        try:

                            score_float = float(score_val)

                            if 0 < score_float <= 1.0:
                                score_display = round(
                                    score_float * 100,
                                    1
                                )
                            else:
                                score_display = round(
                                    score_float,
                                    1
                                )

                        except (ValueError, TypeError):

                            score_display = 0.0

                        # ------------------------------------------
                        # الحالة
                        # ------------------------------------------

                        status_tag = cand_view.get(
                            "match_status",
                            ""
                        )

                        status_str = (
                            f" — {status_tag}"
                            if status_tag
                            else ""
                        )

                        expander_title = (
                            f"💼 {job_title} | "
                            f"نسبة التوافق: {score_display}%"
                            f"{status_str}"
                        )

                        # ------------------------------------------
                        # البطاقة المهنية
                        # ------------------------------------------

                        with st.expander(
                            expander_title,
                            expanded=False
                        ):

                            # ==================================================
                            # المصدر الوحيد للتحليل التفصيلي
                            # ==================================================

                            render_professional_xai(
                                rec,
                                candidate_view=cand_view,
                                breakdown=rec.get(
                                    "breakdown",
                                    {}
                                )
                            )

                else:

                    st.info(
                        "🎯 لا توجد توصيات محددة الآن. "
                        "قم بالتقديم لوظيفة أولاً لتحليل بياناتك."
                    )

            else:

                st.warning(
                    "⚠️ لم أتمكن من جلب التوصيات من السيرفر."
                )

        except Exception as e:

            st.error(
                f"❌ خطأ في الاتصال بالسيرفر لجلب التوصيات: {e}"
            )

# ======================== قسم: ملفي الشخصي ورفع الملفات الفعلي ========================
elif page == "ملفي الشخصي":
    st.markdown(f'<div class="portal-hero"><h2>الملف الشخصي الرقمي</h2><p>إدارة بياناتك ورفع السيرة الذاتية لبدء التحليل الذكي.</p></div>', unsafe_allow_html=True)
    st.title("👤 إعدادات الملف الشخصي الرقمي")
    
    st.text_input("الاسم الكامل:", value=current_user_name)
    st.text_input("البريد الإلكتروني:", value=st.session_state.get("email", "email@example.com"))
    
    st.markdown("---")
    st.subheader("📄 رفع وتحديث السيرة الذاتية للتحليل الذكي")
    
    selected_job_id = st.session_state.get("selected_job_id")
    selected_job_title = st.session_state.get("selected_job_title")
    selected_job_description = st.session_state.get("selected_job_description", "")
    
    if selected_job_id:
        st.info(f"🎯 أنت تقوم الآن بالتقديم على وظيفة: **{selected_job_title}**")
    else:
        st.warning("⚠️ يرجى الذهاب إلى قسم 'الوظائف المتاحة' واختيار وظيفة عبر الضغط على 'تقديم الآن' أولاً.")

    uploaded_cv = st.file_uploader("اختر ملف سيرتك الذاتية (نقبل صيغ PDF أو DOCX):", type=['pdf', 'docx'])
    
    if uploaded_cv and selected_job_id:
        if st.button("🚀 تأكيد التقديم وبدء فرز الذكاء الاصطناعي", width="stretch"):
            with st.spinner("جاري إرسال السيرة الذاتية وتحليل الأوزان التقديرية..."):
                try:
                    job_id_int = int(selected_job_id) if selected_job_id else 1
                    current_user_id = st.session_state.get("user_id") or st.session_state.get("id") or st.session_state.get("uid")
                    
                    if not current_user_id:
                        st.error("❌ لا يمكن إتمام التقديم؛ معرّف المستخدم غير متوفر بالجلسة الحالية. يرجى إعادة تسجيل الدخول.")
                    else:
                        file_bytes = uploaded_cv.getvalue()

                        # تقديم الطلب مباشرة للـ Backend Server
                        files = {
                            "file": (uploaded_cv.name, file_bytes, uploaded_cv.type)
                        }
                        
                        data = {
                            "job_id": job_id_int,
                            "user_id": int(current_user_id),
                            "applicant_email": st.session_state.get("email"),
                            "applicant_name": current_user_name,
                            "role": "applicant"
                        }
                        
                        response = requests.post(f"{API_BASE_URL}/applications/apply", files=files, data=data)
                        
                        if response.status_code in [200, 201]:
                            st.success(f"🎉 تم التقديم ومطابقة ملف الـ CV بنجاح على وظيفة '{selected_job_title}'!")
                            st.balloons()
                            st.session_state["selected_job_id"] = None
                            st.session_state["selected_job_title"] = None
                            st.session_state["selected_job_description"] = None
                        else:
                            try:
                                error_detail = response.json().get("detail", "خطأ غير معروف")
                            except:
                                error_detail = response.text
                            st.error(f"❌ خطأ السيرفر ({response.status_code}): {error_detail}")

                except Exception as e:
                    st.error(f"❌ حدث خطأ غير متوقع أثناء معالجة أو إرسال الملف: {str(e)}")