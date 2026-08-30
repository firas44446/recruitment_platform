"""
srie/skill_graph.py
وحدة Dynamic Skill Graph الشاملة داخل المعمارية الجديدة
"""

import string
from typing import List, Set, Dict

class DynamicSkillGraph:
    def __init__(self):
        # خريطة العلاقات الهرمية للمجالات التقنية الكبرى
        self.taxonomy: Dict[str, dict] = {
            # --- مجال الذكاء الاصطناعي وتعلم الآلة ---
            "machine learning": {
                "parent": "artificial intelligence",
                "children": ["tensorflow", "pytorch", "scikit-learn", "sklearn", "keras", "xgboost", "lightgbm", "catboost"]
            },
            "deep learning": {
                "parent": "machine learning",
                "children": ["tensorflow", "pytorch", "keras", "cnn", "rnn", "transformers", "yolo", "bert"]
            },
            "natural language processing": {
                "parent": "artificial intelligence",
                "children": ["spacy", "nltk", "bert", "transformers", "llm", "langchain", "fasttext", "camel-tools"]
            },

            # --- مجال تطوير البرمجيات والويب (Python Ecosystem) ---
            "python": {
                "parent": "software development",
                "children": ["fastapi", "flask", "django", "pandas", "numpy", "scipy", "streamlit", "celery", "pytest"]
            },
            "backend development": {
                "parent": "software development",
                "children": ["fastapi", "django", "flask", "node.js", "express", "spring boot", "laravel", "nest.js"]
            },

            # --- مجال قواعد البيانات وهندسة البيانات ---
            "databases": {
                "parent": "data engineering",
                "children": ["sql", "postgresql", "mysql", "sqlite", "mongodb", "redis", "elasticsearch", "oracle"]
            },
            "data engineering": {
                "parent": "data science",
                "children": ["sql", "postgresql", "apache spark", "hadoop", "airflow", "kafka", "etl", "dbt"]
            }
        }
        
        self.child_to_parents: Dict[str, Set[str]] = {}
        self._build_reverse_index()

    def _build_reverse_index(self):
        """بناء دليل عكسي لربط التقنية بالآباء والمجالات"""
        for parent, info in self.taxonomy.items():
            parent_clean = parent.lower()
            grandparent = info.get("parent")

            for child in info.get("children", []):
                child_clean = child.lower()
                if child_clean not in self.child_to_parents:
                    self.child_to_parents[child_clean] = set()
                
                self.child_to_parents[child_clean].add(parent_clean)
                if grandparent:
                    self.child_to_parents[child_clean].add(grandparent.lower())

    def expand_skills(self, skills_list: List[str]) -> List[str]:
        """توسيع قائمة مهارات المتقدم تلقائياً بالبحث عبر الأبناء والأباء"""
        if not skills_list:
            return []

        expanded_skills = set()

        for raw_skill in skills_list:
            if not raw_skill or not isinstance(raw_skill, str):
                continue

            skill = raw_skill.strip()
            skill_lower = skill.lower()
            expanded_skills.add(skill)

            # 1. البحث السريع في child_to_parents إن وجد
            if hasattr(self, 'child_to_parents') and skill_lower in self.child_to_parents:
                for parent_skill in self.child_to_parents[skill_lower]:
                    expanded_skills.add(parent_skill)

            # 2. البحث في taxonomy العادي عبر الأب المباشر
            if hasattr(self, 'taxonomy') and isinstance(self.taxonomy, dict):
                # أ. إذا كانت مهارة المتقدم مفتاحاً رئيسياً ولها parent
                if skill_lower in self.taxonomy:
                    parent = self.taxonomy[skill_lower].get("parent")
                    if parent:
                        expanded_skills.add(parent)

                # ب. إذا كانت مهارة المتقدم (مثل fastapi) موجودة داخل قائمة children لأي عقدة (مثل backend development)
                for node_name, node_data in self.taxonomy.items():
                    if isinstance(node_data, dict):
                        children = [c.lower() for c in node_data.get("children", []) if isinstance(c, str)]
                        if skill_lower in children:
                            expanded_skills.add(node_name)  # يضيف backend development
                            
                            # إضافة الأب الأعلى (software development) إن وجد
                            grand_parent = node_data.get("parent")
                            if grand_parent:
                                expanded_skills.add(grand_parent)

        return list(expanded_skills)

    def calculate_graph_similarity(self, job_skills: List[str], candidate_skills: List[str]) -> float:
        """حساب نسبة التغطية الهرمية مع تنظيف آمن لعلامات الترقيم"""
        if not job_skills:
            return 1.0
            
        expanded_candidate = set(s.lower() for s in self.expand_skills(candidate_skills))
        matched_count = 0

        for j_skill in job_skills:
            if not j_skill or not isinstance(j_skill, str):
                continue
            
            # تنظيف الترقيم بأمان لتفادي خطأ AttributeError
            j_clean = j_skill.strip().strip(string.punctuation).lower()
            
            if j_clean in expanded_candidate:
                matched_count += 1
            else:
                if any(j_clean in cand or cand in j_clean for cand in expanded_candidate):
                    matched_count += 0.85

        return min(1.0, matched_count / len(job_skills))


skill_graph_engine = DynamicSkillGraph()