"""Skill dictionary + extractor shared by the ETL, the Flask ingest service and tests."""
import re

SKILLS = {
    "SQL": "Database", "PostgreSQL": "Database", "MySQL": "Database",
    "Python": "Programming", "Pandas": "Programming", "NumPy": "Programming",
    "Excel": "Spreadsheet", "Power Query": "BI", "DAX": "BI",
    "Power BI": "BI", "Tableau": "BI", "Looker": "BI",
    "Statistics": "Analytics", "A/B Testing": "Analytics", "Machine Learning": "Analytics",
    "Airflow": "Data Engineering", "dbt": "Data Engineering", "Spark": "Data Engineering",
    "Snowflake": "Cloud", "BigQuery": "Cloud", "AWS": "Cloud", "Azure": "Cloud",
    "Git": "Tools",
}

_ALIASES = {
    "Power BI": r"power\s?bi",
    "A/B Testing": r"a/b\s?test\w*",
    "Machine Learning": r"machine learning|\bml\b",
    "Statistics": r"statistic\w*",
    "PostgreSQL": r"postgres(?:ql)?",
    "SQL": r"(?<!my)(?<!postgre)\bsql\b",
}


def _pattern(skill):
    body = _ALIASES.get(skill, r"\b" + re.escape(skill.lower()) + r"\b")
    return re.compile(body, re.IGNORECASE)


_PATTERNS = {s: _pattern(s) for s in SKILLS}


def extract_skills(text):
    """Return the skills mentioned in a job description, in dictionary order."""
    return [s for s, p in _PATTERNS.items() if p.search(text or "")]
