-- business_questions.sql
-- Run against job_market.db (built by build_db.py)
-- Each query answers one business question a recruiter/analyst would care about.

-- Q1: Which categories/skills (tags) appear most often across postings?
SELECT tag, COUNT(*) AS postings
FROM tags
GROUP BY tag
ORDER BY postings DESC
LIMIT 15;

-- Q2: What share of postings offer remote work?
SELECT
    work_arrangement,
    COUNT(*) AS postings,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM jobs), 1) AS pct_of_total
FROM jobs
GROUP BY work_arrangement;

-- Q3: Which companies are hiring most actively (posting the most roles)?
SELECT company_name, COUNT(*) AS open_roles
FROM jobs
GROUP BY company_name
ORDER BY open_roles DESC
LIMIT 10;

-- Q4: Which locations have the most postings?
SELECT location, COUNT(*) AS postings
FROM jobs
GROUP BY location
ORDER BY postings DESC
LIMIT 10;

-- Q5: How does remote availability differ by top category/tag?
SELECT
    t.tag,
    COUNT(*) AS postings,
    SUM(CASE WHEN j.remote = 1 THEN 1 ELSE 0 END) AS remote_postings,
    ROUND(100.0 * SUM(CASE WHEN j.remote = 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_remote
FROM tags t
JOIN jobs j ON j.job_id = t.job_id
GROUP BY t.tag
HAVING postings >= 2
ORDER BY postings DESC;

-- Q6: What job types (internship, experienced, etc.) are most common?
SELECT
    CASE WHEN job_types = '' THEN 'Not specified' ELSE job_types END AS job_type,
    COUNT(*) AS postings
FROM jobs
GROUP BY job_type
ORDER BY postings DESC;

-- Q7: Posting recency - how fresh is the dataset (days since posted)?
SELECT
    MIN(days_since_posted) AS most_recent,
    MAX(days_since_posted) AS oldest,
    ROUND(AVG(days_since_posted), 1) AS avg_days_old
FROM jobs;
