"""CSV / dict -> PostgreSQL loader. Idempotent: re-running never duplicates jobs."""
import csv
import sys

from common.db import get_conn
from etl.skills import SKILLS, extract_skills

REQUIRED = ["title", "company", "city", "posted_date", "description"]


def validate(row):
    missing = [c for c in REQUIRED if not str(row.get(c, "")).strip()]
    if missing:
        raise ValueError(f"missing fields: {', '.join(missing)}")
    lo, hi = row.get("salary_min_lpa"), row.get("salary_max_lpa")
    if lo not in (None, "") and hi not in (None, "") and float(hi) < float(lo):
        raise ValueError("salary_max_lpa < salary_min_lpa")


def _num(v, cast=float):
    return None if v in (None, "") else cast(v)


def seed_skills(cur):
    for name, cat in SKILLS.items():
        cur.execute("INSERT INTO dim_skill(skill_name, category) VALUES (%s,%s) "
                    "ON CONFLICT (skill_name) DO NOTHING", (name, cat))


def _dim_id(cur, table, id_col, name_col, name, extra_cols=(), extra_vals=()):
    cols = ", ".join((name_col, *extra_cols))
    marks = ", ".join(["%s"] * (1 + len(extra_cols)))
    cur.execute(f"INSERT INTO {table}({cols}) VALUES ({marks}) "
                f"ON CONFLICT ({name_col}) DO NOTHING", (name, *extra_vals))
    cur.execute(f"SELECT {id_col} FROM {table} WHERE {name_col}=%s", (name,))
    return cur.fetchone()[0]


def load_rows(rows):
    """Insert rows; return (inserted, skipped_duplicates). Raises on invalid rows."""
    inserted = skipped = 0
    with get_conn() as conn, conn.cursor() as cur:
        seed_skills(cur)
        for r in rows:
            validate(r)
            cid = _dim_id(cur, "dim_company", "company_id", "name", r["company"],
                          ("industry", "size_band"), (r.get("industry"), r.get("size_band")))
            lid = _dim_id(cur, "dim_location", "location_id", "city", r["city"],
                          ("state",), (r.get("state"),))
            cur.execute(
                """INSERT INTO fact_job(title, company_id, location_id, posted_date,
                       experience_min, experience_max, salary_min_lpa, salary_max_lpa,
                       work_mode, source, description)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                   ON CONFLICT (title, company_id, location_id, posted_date) DO NOTHING
                   RETURNING job_id""",
                (r["title"], cid, lid, r["posted_date"],
                 _num(r.get("experience_min"), int) or 0, _num(r.get("experience_max"), int),
                 _num(r.get("salary_min_lpa")), _num(r.get("salary_max_lpa")),
                 r.get("work_mode") or None, r.get("source"), r["description"]))
            hit = cur.fetchone()
            if not hit:
                skipped += 1
                continue
            for skill in extract_skills(r["description"]):
                cur.execute("INSERT INTO bridge_job_skill(job_id, skill_id) "
                            "SELECT %s, skill_id FROM dim_skill WHERE skill_name=%s "
                            "ON CONFLICT DO NOTHING", (hit[0], skill))
            inserted += 1
    return inserted, skipped


def load_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return load_rows(list(csv.DictReader(f)))


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "data/jobs_sample.csv"
    ins, skip = load_csv(path)
    print(f"Inserted {ins}, skipped {skip} duplicates")
