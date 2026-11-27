# SkillScope — Data Job Market Intelligence Platform

Which skills should a fresher learn next to get hired (and paid more) as a data analyst in India?
SkillScope turns job postings into a PostgreSQL warehouse and answers that question through
three services, each with a distinct job.

| Layer | Tech | Role |
|---|---|---|
| Warehouse | PostgreSQL, SQL | Star schema (`fact_job`, `dim_*`, `bridge_job_skill`) + analytical views |
| ETL | Python | Skill extraction (regex NLP), validation, idempotent loading |
| Ingestion | **Flask** | `POST /ingest/job`, `POST /ingest/csv` - validates and loads new postings |
| Analytics API | **FastAPI** | Typed endpoints: top skills, salary premium, co-occurrence, trends, **skill-gap `/roadmap`** |
| Back office + dashboard | **Django** | Admin to browse/search/curate jobs, server-rendered KPI dashboard |

## Run it
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env && export DATABASE_URL=postgresql://skillscope:skillscope@localhost:5432/skillscope

docker compose up -d db                      # creates schema.sql + views.sql automatically
python -m etl.generate_sample_data           # -> data/jobs_sample.csv (3,000 rows)
python -m etl.load data/jobs_sample.csv      # loads warehouse

uvicorn api_fastapi.main:app --port 8000     # docs at http://localhost:8000/docs
python -m ingest_flask.app                   # http://localhost:5000
cd dashboard_django && python manage.py runserver 8001   # http://localhost:8001 , /admin
```
Try: `GET /roadmap?have=SQL,Python,Excel,Power BI&fresher=true`
Admin login: `cd dashboard_django && python manage.py createsuperuser` (the tables are
unmanaged, so skip `migrate` for `jobs`; `migrate` is only needed for Django's auth tables).

## Important: be honest about the data
The bundled dataset is **synthetic** (generated with seniority, city and skill-based salary rules),
so findings are not real market facts. Before putting numbers on your resume, replace it with real
data (a Kaggle jobs dataset, your own manually collected postings, or an export) in the same CSV
columns, and say "synthetic data used for demo" in the repo until then.

## Why three frameworks?
In production you would normally pick one. Here each is used where it is strongest, to show you
can work with all of them: Flask (small ingestion edge), FastAPI (typed async-ready API with
auto docs), Django (ORM + admin for data curation). Be ready to explain this trade-off in interviews.

## Resume bullets (edit the numbers to match real data)
- Designed a PostgreSQL star schema and Python ETL loading job postings with regex-based skill
  extraction and idempotent upserts; wrote window-function and CTE queries for trend analysis.
- Built a FastAPI analytics service and a skill-gap recommender that ranks skills by demand
  and salary premium for a given candidate profile.
- Built a Flask ingestion service with validation and a Django admin/dashboard for data curation.

## Next steps that make it stand out
1. Swap in real data and publish 3-4 findings in the README with screenshots.
2. Connect Power BI to the `v_*` views and add the `.pbix` + screenshots (matches your skillset).
3. Add Docker for all services, GitHub Actions running `pytest`, and a deployed demo.
