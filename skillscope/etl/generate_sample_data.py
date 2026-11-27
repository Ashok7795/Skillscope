"""Generates a realistic *synthetic* dataset of Indian data-job postings.

Salary is driven by seniority + skill premiums + noise, so the analytics have a
real signal to find. Replace this with a real dataset (Kaggle / scraped /
exported) using the same CSV columns when you have one.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

from etl.skills import SKILLS

random.seed(42)

CITIES = [("Bengaluru", "Karnataka", 0.38), ("Hyderabad", "Telangana", 0.16),
          ("Pune", "Maharashtra", 0.13), ("Chennai", "Tamil Nadu", 0.10),
          ("Gurugram", "Haryana", 0.10), ("Mumbai", "Maharashtra", 0.09),
          ("Kolkata", "West Bengal", 0.04)]
CITY_MULT = {"Bengaluru": 1.12, "Hyderabad": 1.0, "Pune": 0.95, "Chennai": 0.93,
             "Gurugram": 1.05, "Mumbai": 1.08, "Kolkata": 0.85}

COMPANIES = [("Finlytics", "Fintech", "Startup"), ("CartNest", "E-commerce", "Mid"),
             ("MedInsight", "Healthcare", "Mid"), ("RouteWise", "Logistics", "Large"),
             ("EduPulse", "EdTech", "Startup"), ("BankOne Digital", "Banking", "Large"),
             ("StreamBox", "Media", "Mid"), ("AgriGrid", "AgriTech", "Startup"),
             ("TelcoNova", "Telecom", "Large"), ("GreenVolt", "Energy", "Mid"),
             ("PayLoop", "Fintech", "Mid"), ("ShopSphere", "E-commerce", "Large"),
             ("InsureHub", "Insurance", "Large"), ("TravelKite", "Travel", "Mid"),
             ("HealthBridge", "Healthcare", "Startup")]

LEVELS = [  # title, exp_min, exp_max, base LPA, weight
    ("Data Analyst Intern", 0, 0, 3.0, 0.15), ("Junior Data Analyst", 0, 2, 4.8, 0.30),
    ("Data Analyst", 1, 4, 7.5, 0.25), ("Business Analyst", 1, 4, 7.0, 0.12),
    ("BI Developer", 2, 5, 9.5, 0.08), ("Senior Data Analyst", 4, 8, 14.0, 0.07),
    ("Analytics Engineer", 3, 7, 16.0, 0.03)]

PREMIUM = {"SQL": 0.0, "Excel": -0.3, "Python": 0.9, "Power BI": 0.5, "Tableau": 0.6,
           "Statistics": 0.7, "Machine Learning": 2.2, "Airflow": 2.0, "dbt": 2.0,
           "Spark": 2.4, "Snowflake": 1.8, "BigQuery": 1.6, "AWS": 1.5, "Azure": 1.3,
           "DAX": 0.6, "Power Query": 0.3, "A/B Testing": 1.2, "Looker": 0.7,
           "Pandas": 0.6, "NumPy": 0.4, "PostgreSQL": 0.3, "MySQL": 0.0, "Git": 0.2}
CORE = ["SQL", "Excel", "Python", "Power BI"]
CORE_P = [0.95, 0.85, 0.6, 0.5]


def pick_skills(level_idx):
    skills = {s for s, p in zip(CORE, CORE_P) if random.random() < p}
    pool = [s for s in SKILLS if s not in CORE]
    extra = random.randint(1, 3) + (level_idx // 2)
    skills.update(random.sample(pool, k=min(extra, len(pool))))
    if "Power BI" in skills and random.random() < 0.5:
        skills.update(["DAX", "Power Query"])
    if "Python" in skills and random.random() < 0.5:
        skills.add("Pandas")
    return sorted(skills)


def main(n=3000, out="data/jobs_sample.csv"):
    today = date.today()
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    rows, seen = [], set()
    while len(rows) < n:
        li = random.choices(range(len(LEVELS)), [l[4] for l in LEVELS])[0]
        title, emin, emax, base, _ = LEVELS[li]
        company, industry, size = random.choice(COMPANIES)
        city, state, _w = random.choices(CITIES, [c[2] for c in CITIES])[0]
        posted = today - timedelta(days=random.randint(0, 364))
        key = (title, company, city, posted)
        if key in seen:
            continue
        seen.add(key)
        skills = pick_skills(li)
        sal = (base + sum(PREMIUM[s] for s in skills)) * CITY_MULT[city]
        sal *= {"Startup": 0.95, "Mid": 1.0, "Large": 1.08}[size] * random.uniform(0.9, 1.1)
        smin, smax = round(sal * 0.88, 2), round(sal * 1.12, 2)
        desc = (f"{company} is hiring a {title} in {city}. You will build dashboards and "
                f"analyse business data. Required skills: {', '.join(skills)}. "
                f"Experience: {emin}-{emax} years.")
        rows.append({"title": title, "company": company, "industry": industry,
                     "size_band": size, "city": city, "state": state,
                     "posted_date": posted.isoformat(), "experience_min": emin,
                     "experience_max": emax, "salary_min_lpa": smin,
                     "salary_max_lpa": smax,
                     "work_mode": random.choices(["Onsite", "Hybrid", "Remote"], [0.45, 0.4, 0.15])[0],
                     "source": random.choice(["Unstop", "LinkedIn", "Naukri", "Company site"]),
                     "description": desc})
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} rows to {out}")


if __name__ == "__main__":
    main()
