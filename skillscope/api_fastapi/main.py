"""FastAPI analytics service: typed, documented (/docs) read-only API over the warehouse
views, including the personalised skill-gap recommender."""
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from common.db import query

app = FastAPI(title="SkillScope Analytics API", version="1.0")


class SkillDemand(BaseModel):
    skill_name: str
    category: Optional[str]
    job_count: int
    demand_pct: float


class SkillSalary(BaseModel):
    skill_name: str
    job_count: int
    avg_lpa: float
    premium_lpa: float


class Recommendation(BaseModel):
    skill_name: str
    demand_pct: float
    premium_lpa: float
    score: float
    often_paired_with_yours: list[str]


@app.get("/health")
def health():
    return {"status": "ok", "service": "analytics"}


def _top_skills(limit, city, fresher):
    sql = """
        WITH scope AS (
            SELECT j.job_id FROM fact_job j
            JOIN dim_location l ON l.location_id = j.location_id
            WHERE (%(city)s::text IS NULL OR l.city = %(city)s)
              AND (NOT %(fresher)s OR j.experience_min = 0)
        )
        SELECT s.skill_name, s.category, COUNT(*)::int AS job_count,
               ROUND(100.0 * COUNT(*) / NULLIF((SELECT COUNT(*) FROM scope), 0), 1)::float AS demand_pct
        FROM scope sc
        JOIN bridge_job_skill b ON b.job_id = sc.job_id
        JOIN dim_skill s ON s.skill_id = b.skill_id
        GROUP BY s.skill_name, s.category
        ORDER BY job_count DESC LIMIT %(limit)s"""
    return query(sql, {"city": city, "fresher": fresher, "limit": limit})


def _skill_salary(min_jobs):
    return query("""SELECT skill_name, job_count::int, avg_lpa::float, premium_lpa::float
                    FROM v_skill_salary WHERE job_count >= %s
                    ORDER BY premium_lpa DESC""", (min_jobs,))


@app.get("/skills/top", response_model=list[SkillDemand])
def top_skills(limit: int = Query(10, ge=1, le=50), city: Optional[str] = None,
               fresher: bool = False):
    """Most demanded skills, optionally for one city and/or fresher-friendly roles (0 yrs exp)."""
    return _top_skills(limit, city, fresher)


@app.get("/skills/salary", response_model=list[SkillSalary])
def skill_salary(min_jobs: int = Query(30, ge=1)):
    """Average salary (LPA) of jobs requiring each skill, and premium vs overall average."""
    return _skill_salary(min_jobs)


@app.get("/skills/pairs")
def skill_pairs(skill: str, limit: int = Query(8, ge=1, le=30)):
    """Skills that most often appear together with the given skill."""
    rows = query("""SELECT CASE WHEN skill_a=%(s)s THEN skill_b ELSE skill_a END AS partner,
                           together::int
                    FROM v_skill_pairs WHERE skill_a=%(s)s OR skill_b=%(s)s
                    ORDER BY together DESC LIMIT %(n)s""", {"s": skill, "n": limit})
    if not rows:
        raise HTTPException(404, f"no data for skill '{skill}'")
    return rows


@app.get("/trends/monthly")
def monthly_trend(skill: str):
    """Monthly postings mentioning a skill and its share of that month's jobs."""
    return query("""
        WITH m AS (SELECT date_trunc('month', posted_date)::date AS month, COUNT(*) AS total
                   FROM fact_job GROUP BY 1),
             k AS (SELECT date_trunc('month', j.posted_date)::date AS month, COUNT(*) AS cnt
                   FROM fact_job j JOIN bridge_job_skill b ON b.job_id=j.job_id
                   JOIN dim_skill s ON s.skill_id=b.skill_id WHERE s.skill_name=%s GROUP BY 1)
        SELECT m.month, COALESCE(k.cnt,0)::int AS postings,
               ROUND(100.0*COALESCE(k.cnt,0)/m.total,1)::float AS share_pct
        FROM m LEFT JOIN k USING (month) ORDER BY m.month""", (skill,))


@app.get("/roadmap", response_model=list[Recommendation])
def roadmap(have: str = Query(..., description="comma-separated, e.g. SQL,Python,Excel"),
            fresher: bool = True, limit: int = Query(5, ge=1, le=15)):
    """Skill-gap recommender: which skill should you learn next?
    score = demand_pct x (1 + salary premium / 5), among skills you don't have yet.
    Also lists which of your current skills it is most often paired with."""
    mine = {s.strip() for s in have.split(",") if s.strip()}
    demand = {r["skill_name"]: r for r in _top_skills(50, None, fresher)}
    salary = {r["skill_name"]: r for r in _skill_salary(1)}
    out = []
    for name, d in demand.items():
        if name in mine or name not in salary:
            continue
        prem = salary[name]["premium_lpa"]
        pairs = query("""SELECT CASE WHEN skill_a=%(s)s THEN skill_b ELSE skill_a END AS partner
                         FROM v_skill_pairs WHERE skill_a=%(s)s OR skill_b=%(s)s
                         ORDER BY together DESC""", {"s": name})
        paired = [p["partner"] for p in pairs if p["partner"] in mine][:3]
        out.append({"skill_name": name, "demand_pct": d["demand_pct"], "premium_lpa": prem,
                    "score": round(d["demand_pct"] * (1 + prem / 5), 1),
                    "often_paired_with_yours": paired})
    return sorted(out, key=lambda r: r["score"], reverse=True)[:limit]
