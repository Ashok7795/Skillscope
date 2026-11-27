from etl.skills import extract_skills


def test_basic_extraction():
    got = extract_skills("Need SQL, Python and Power BI; DAX a plus")
    assert {"SQL", "Python", "Power BI", "DAX"} <= set(got)


def test_postgres_is_not_sql_false_positive():
    got = extract_skills("Experience with PostgreSQL required")
    assert "PostgreSQL" in got and "SQL" not in got


def test_aliases_and_case():
    got = extract_skills("powerbi dashboards, A/B tests, machine learning")
    assert {"Power BI", "A/B Testing", "Machine Learning"} <= set(got)


def test_empty():
    assert extract_skills("") == [] and extract_skills(None) == []
