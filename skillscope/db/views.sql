CREATE OR REPLACE VIEW v_job_mid AS
SELECT job_id, (salary_min_lpa + salary_max_lpa) / 2 AS mid_lpa
FROM fact_job
WHERE salary_min_lpa IS NOT NULL AND salary_max_lpa IS NOT NULL;

CREATE OR REPLACE VIEW v_skill_demand AS
SELECT s.skill_name, s.category,
       COUNT(*) AS job_count,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM fact_job), 1) AS demand_pct
FROM bridge_job_skill b
JOIN dim_skill s ON s.skill_id = b.skill_id
GROUP BY s.skill_name, s.category;

CREATE OR REPLACE VIEW v_skill_salary AS
SELECT s.skill_name,
       COUNT(*) AS job_count,
       ROUND(AVG(m.mid_lpa), 2) AS avg_lpa,
       ROUND(AVG(m.mid_lpa) - (SELECT AVG(mid_lpa) FROM v_job_mid), 2) AS premium_lpa
FROM bridge_job_skill b
JOIN dim_skill s ON s.skill_id = b.skill_id
JOIN v_job_mid m ON m.job_id = b.job_id
GROUP BY s.skill_name;

CREATE OR REPLACE VIEW v_skill_pairs AS
SELECT a.skill_name AS skill_a, c.skill_name AS skill_b, COUNT(*) AS together
FROM bridge_job_skill x
JOIN bridge_job_skill y ON x.job_id = y.job_id AND x.skill_id < y.skill_id
JOIN dim_skill a ON a.skill_id = x.skill_id
JOIN dim_skill c ON c.skill_id = y.skill_id
GROUP BY a.skill_name, c.skill_name;
