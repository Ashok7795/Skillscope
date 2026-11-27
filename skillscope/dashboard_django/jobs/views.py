from django.db import connection
from django.shortcuts import render


def _rows(sql, params=None):
    with connection.cursor() as cur:
        cur.execute(sql, params or [])
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]


def dashboard(request):
    kpis = _rows("""SELECT COUNT(*) AS jobs,
                           ROUND(AVG((salary_min_lpa+salary_max_lpa)/2),1) AS avg_lpa,
                           COUNT(*) FILTER (WHERE experience_min=0) AS fresher_jobs,
                           COUNT(*) FILTER (WHERE work_mode='Remote') AS remote_jobs
                    FROM fact_job""")[0]
    top = _rows("SELECT skill_name, demand_pct FROM v_skill_demand ORDER BY job_count DESC LIMIT 10")
    premium = _rows("""SELECT skill_name, avg_lpa, premium_lpa FROM v_skill_salary
                       WHERE job_count >= 30 ORDER BY premium_lpa DESC LIMIT 8""")
    cities = _rows("""SELECT l.city, COUNT(*) AS jobs,
                             ROUND(AVG((f.salary_min_lpa+f.salary_max_lpa)/2),1) AS avg_lpa
                      FROM fact_job f JOIN dim_location l ON l.location_id=f.location_id
                      GROUP BY l.city ORDER BY jobs DESC""")
    return render(request, "jobs/dashboard.html", {
        "kpis": kpis, "top": top, "premium": premium, "cities": cities,
        "labels": [t["skill_name"] for t in top],
        "values": [float(t["demand_pct"]) for t in top]})
