WITH cohorts AS (
 SELECT user_id, signup, date_trunc('month',signup)::date AS cohort FROM users
), sizes AS (
 SELECT cohort, count(*) AS cohort_size FROM cohorts GROUP BY cohort
), active AS (
 SELECT c.cohort, (extract(year FROM age(date_trunc('month',v.visit_date),c.cohort))*12
 + extract(month FROM age(date_trunc('month',v.visit_date),c.cohort)))::int AS month,
 count(DISTINCT c.user_id) AS active_users
 FROM cohorts c JOIN visits v USING(user_id)
 WHERE v.visit_date BETWEEN c.signup AND DATE '2025-07-31' GROUP BY 1,2
)
SELECT a.*, s.cohort_size, a.active_users::numeric/s.cohort_size AS retention
FROM active a JOIN sizes s USING(cohort) ORDER BY 1,2;
