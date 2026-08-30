"""
وحدة تنظيف النصوص واستخراج البيانات التعريفية (SRIE Cleaner Layer)
"""

import re

def clean_and_extract_metadata(raw_text: str) -> dict:
    """
    تنظيف المسافات والتنسيقات واستخراج معلومات الاتصال الأوليّة.
    """
    if not raw_text:
        return {
            "clean_text": "",
            "metadata": {"email": None, "phone": None, "urls": []}
        }

    # 1. استخراج البريد الإلكتروني
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    emails = re.findall(email_pattern, raw_text)
    email = emails[0] if emails else None

    # 2. استخراج رقم الهاتف
    phone_pattern = r'(\+?\d{1,3}[-.\s]?)?\(?\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}'
    phones = re.findall(phone_pattern, raw_text)
    phone = phones[0] if phones else None

    # 3. استخراج الروابط (LinkedIn / GitHub / Portfolio)
    url_pattern = r'https?://[^\s]+'
    urls = re.findall(url_pattern, raw_text)

    # 4. تنظيف النص الموجه للذكاء الاصطناعي
    # إزالة الأسطر الفارغة المتكررة والرموز الخاصة الشاذة مع الاحتفاظ بالحروف والترقيم الأساسي
    text = re.sub(r'\s+', ' ', raw_text)
    text = text.strip()

    return {
        "clean_text": text,
        "metadata": {
            "email": email,
            "phone": phone,
            "urls": urls
        }
    }