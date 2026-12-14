USE urban_pulse_db;

-- Q1. Total distinct requests
SELECT COUNT(DISTINCT unique_key) AS total_requests
FROM nyc_311_requests;

-- Q2. Top 10 complaint categories
SELECT complaint_type,
       COUNT(*) AS total_requests
FROM nyc_311_requests
GROUP BY complaint_type
ORDER BY total_requests DESC
LIMIT 10;

-- Q3. Agency workload distribution
SELECT agency,
       COUNT(*) AS total_requests,
       ROUND(COUNT(*) * 100.0 /
       (SELECT COUNT(*) FROM nyc_311_requests), 2)
       AS workload_percentage
FROM nyc_311_requests
GROUP BY agency
ORDER BY total_requests DESC;

-- Q4. Request volume by borough
SELECT borough,
       COUNT(*) AS total_requests
FROM nyc_311_requests
GROUP BY borough
ORDER BY total_requests DESC;

-- Q5. Monthly request trend
SELECT created_month,
       COUNT(*) AS total_requests
FROM nyc_311_requests
WHERE created_month IS NOT NULL
GROUP BY created_month
ORDER BY created_month;

-- Q6. Demand by weekday and hour
SELECT created_weekday,
       created_hour,
       COUNT(*) AS total_requests
FROM nyc_311_requests
WHERE created_date IS NOT NULL
GROUP BY created_weekday, created_hour
ORDER BY FIELD(created_weekday,
    'Monday', 'Tuesday', 'Wednesday',
    'Thursday', 'Friday', 'Saturday', 'Sunday'),
    created_hour;


-- Q7. Request status distribution
SELECT status,
       COUNT(*) AS total_requests,
       ROUND(COUNT(*) * 100.0 /
       (SELECT COUNT(*) FROM nyc_311_requests), 2)
       AS percentage
FROM nyc_311_requests
GROUP BY status
ORDER BY total_requests DESC;


-- Q8. Descriptive statistics
SELECT COUNT(resolution_hours) AS valid_records,
       ROUND(AVG(resolution_hours), 2) AS mean_hours,
       ROUND(MIN(resolution_hours), 2) AS minimum_hours,
       ROUND(MAX(resolution_hours), 2) AS maximum_hours,
       ROUND(STDDEV_SAMP(resolution_hours), 2)
           AS standard_deviation,
       ROUND(VAR_SAMP(resolution_hours), 2)
           AS variance
FROM nyc_311_requests
WHERE resolution_hours IS NOT NULL;


-- Q9. Median resolution by complaint category
WITH ranked AS (
    SELECT complaint_type,
           resolution_hours,
           ROW_NUMBER() OVER (
               PARTITION BY complaint_type
               ORDER BY resolution_hours
           ) AS rn,
           COUNT(*) OVER (
               PARTITION BY complaint_type
           ) AS n
    FROM nyc_311_requests
    WHERE resolution_hours IS NOT NULL
)
SELECT complaint_type,
       MAX(n) AS valid_records,
       ROUND(AVG(resolution_hours), 2) AS median_hours
FROM ranked
WHERE rn IN (
    FLOOR((n + 1) / 2),
    FLOOR((n + 2) / 2)
)
GROUP BY complaint_type
ORDER BY median_hours DESC;


-- Q10. Median resolution by agency
WITH ranked AS (
    SELECT agency,
           resolution_hours,
           ROW_NUMBER() OVER (
               PARTITION BY agency
               ORDER BY resolution_hours
           ) AS rn,
           COUNT(*) OVER (
               PARTITION BY agency
           ) AS n
    FROM nyc_311_requests
    WHERE resolution_hours IS NOT NULL
)
SELECT agency,
       MAX(n) AS valid_records,
       ROUND(AVG(resolution_hours), 2) AS median_hours
FROM ranked
WHERE rn IN (
    FLOOR((n + 1) / 2),
    FLOOR((n + 2) / 2)
)
GROUP BY agency
ORDER BY median_hours DESC;

-- Q11. IQR-based outlier analysis
SELECT COUNT(*) AS valid_records,
       SUM(CASE
           WHEN resolution_hours > 112.225556
             OR resolution_hours < -64.687778
           THEN 1 ELSE 0
       END) AS outlier_count,
       ROUND(
           AVG(CASE
               WHEN resolution_hours > 112.225556
                 OR resolution_hours < -64.687778
               THEN 1 ELSE 0
           END) * 100, 2
       ) AS outlier_percentage
FROM nyc_311_requests
WHERE resolution_hours IS NOT NULL;


-- Q12. Resolution time distribution
SELECT CASE
           WHEN resolution_hours <= 1
               THEN '01. 0-1 Hour'
           WHEN resolution_hours <= 24
               THEN '02. 1-24 Hours'
           WHEN resolution_hours <= 72
               THEN '03. 24-72 Hours'
           WHEN resolution_hours <= 168
               THEN '04. 3-7 Days'
           ELSE '05. Above 7 Days'
       END AS resolution_bucket,
       COUNT(*) AS total_requests
FROM nyc_311_requests
WHERE resolution_hours IS NOT NULL
GROUP BY resolution_bucket
ORDER BY resolution_bucket;


-- Q13. Geographic complaint concentration
SELECT borough,
       ROUND(latitude, 2) AS latitude_area,
       ROUND(longitude, 2) AS longitude_area,
       COUNT(*) AS total_requests
FROM nyc_311_requests
WHERE usable_coordinates = 1
GROUP BY borough,
         ROUND(latitude, 2),
         ROUND(longitude, 2)
ORDER BY total_requests DESC
LIMIT 20;


-- Q14. Closure rate by borough
SELECT borough,
       COUNT(*) AS total_requests,
       SUM(is_closed) AS closed_requests,
       SUM(CASE WHEN is_closed = 0
           THEN 1 ELSE 0 END) AS open_requests,
       ROUND(AVG(is_closed) * 100, 2)
           AS closure_rate
FROM nyc_311_requests
GROUP BY borough
ORDER BY closure_rate DESC;


-- Q15. High-volume and slow-resolution complaints
WITH ranked AS (
    SELECT complaint_type,
           resolution_hours,
           ROW_NUMBER() OVER (
               PARTITION BY complaint_type
               ORDER BY resolution_hours
           ) AS rn,
           COUNT(*) OVER (
               PARTITION BY complaint_type
           ) AS n
    FROM nyc_311_requests
    WHERE resolution_hours IS NOT NULL
),
medians AS (
    SELECT complaint_type,
           MAX(n) AS valid_records,
           AVG(resolution_hours) AS median_hours
    FROM ranked
    WHERE rn IN (
        FLOOR((n + 1) / 2),
        FLOOR((n + 2) / 2)
    )
    GROUP BY complaint_type
),
volumes AS (
    SELECT complaint_type,
           COUNT(*) AS total_requests
    FROM nyc_311_requests
    GROUP BY complaint_type
)
SELECT v.complaint_type,
       v.total_requests,
       m.valid_records,
       ROUND(m.median_hours, 2) AS median_hours
FROM volumes v
JOIN medians m
    ON v.complaint_type = m.complaint_type
WHERE v.total_requests >= 1000
AND m.median_hours > 72
ORDER BY v.total_requests DESC;
