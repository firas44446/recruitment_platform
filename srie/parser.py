"""
وحدة استخراج النصوص المتقدمة (SRIE Parser Layer)
تستخرج النصوص مع توحيد الأخطاء ومنع انهيار الخادم.
"""

import os
import PyPDF2
import docx2txt

def extract_text_from_file(file_path: str) -> dict:
    """
    تستقبل مسار الملف وترجع كائناً موحداً يحتوي النص الخام والحالة.
    """
    if not os.path.exists(file_path):
        return {
            "success": False,
            "raw_text": "",
            "error": f"File not found: {file_path}",
            "file_type": "unknown"
        }

    ext = os.path.splitext(file_path)[1].lower()
    raw_text = ""

    try:
        if ext == ".pdf":
            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                pages_text = []
                for page in reader.pages:
                    extracted = page.extract_text()
                    if extracted:
                        pages_text.append(extracted)
                raw_text = "\n".join(pages_text)

        elif ext in [".docx", ".doc"]:
            raw_text = docx2txt.process(file_path) or ""

        else:
            return {
                "success": False,
                "raw_text": "",
                "error": f"Unsupported file extension: {ext}",
                "file_type": ext
            }

        cleaned_raw = raw_text.strip()
        return {
            "success": True if cleaned_raw else False,
            "raw_text": cleaned_raw,
            "error": None if cleaned_raw else "Extracted text is empty",
            "file_type": ext
        }

    except Exception as e:
        return {
            "success": False,
            "raw_text": "",
            "error": f"Parsing failed: {str(e)}",
            "file_type": ext
        }