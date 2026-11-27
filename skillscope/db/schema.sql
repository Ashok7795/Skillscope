-- Star schema for data-job postings
CREATE TABLE IF NOT EXISTS dim_company (
    company_id SERIAL PRIMARY KEY,
    name       TEXT NOT NULL UNIQUE,
    industry   TEXT,
    size_band  TEXT
);

CREATE TABLE IF NOT EXISTS dim_location (
    location_id SERIAL PRIMARY KEY,
    city        TEXT NOT NULL UNIQUE,
    state       TEXT
);

CREATE TABLE IF NOT EXISTS dim_skill (
    skill_id   SERIAL PRIMARY KEY,
    skill_name TEXT NOT NULL UNIQUE,
    category   TEXT
);

CREATE TABLE IF NOT EXISTS fact_job (
    job_id         SERIAL PRIMARY KEY,
    title          TEXT NOT NULL,
    company_id     INT NOT NULL REFERENCES dim_company(company_id),
    location_id    INT NOT NULL REFERENCES dim_location(location_id),
    posted_date    DATE NOT NULL,
    experience_min INT NOT NULL DEFAULT 0,
    experience_max INT,
    salary_min_lpa NUMERIC(5,2) CHECK (salary_min_lpa >= 0),
    salary_max_lpa NUMERIC(5,2) CHECK (salary_max_lpa >= salary_min_lpa),
    work_mode      TEXT CHECK (work_mode IN ('Onsite','Hybrid','Remote')),
    source         TEXT,
    description    TEXT,
    UNIQUE (title, company_id, location_id, posted_date)
);

CREATE TABLE IF NOT EXISTS bridge_job_skill (
    job_id   INT REFERENCES fact_job(job_id) ON DELETE CASCADE,
    skill_id INT REFERENCES dim_skill(skill_id),
    PRIMARY KEY (job_id, skill_id)
);

CREATE INDEX IF NOT EXISTS idx_job_posted ON fact_job(posted_date);
CREATE INDEX IF NOT EXISTS idx_job_location ON fact_job(location_id);
CREATE INDEX IF NOT EXISTS idx_bridge_skill ON bridge_job_skill(skill_id);
