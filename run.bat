@echo off
echo 🚀 تشغيل منصة التوظيف الذكية...
echo.
echo 1. تشغيل خادم API...
start uvicorn main:app --reload --port 8000
echo 2. API يعمل على http://localhost:8000
echo 3. الآن يمكنك تشغيل أي واجهة:
echo    streamlit run portals/hr_dashboard.py
pause