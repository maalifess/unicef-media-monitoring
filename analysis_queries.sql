-- ============================================
-- UNICEF Vaccination Campaign Media Analysis
-- Author: Ahmed Ali Tareen
-- Data: HPV & MR Monitoring Sep25-Jan26
-- ============================================


-- 1. Basic data preview
SELECT *
FROM media_monitoring
LIMIT 10;


-- 2. Total mentions per province
SELECT province, COUNT(*) AS total_mentions
FROM media_monitoring
GROUP BY province
ORDER BY total_mentions DESC;


-- 3. Overall tone breakdown
SELECT tone, COUNT(*) AS total
FROM media_monitoring
GROUP BY tone
ORDER BY total DESC;


-- 4. Tone breakdown per province
SELECT province, tone, COUNT(*) AS total
FROM media_monitoring
GROUP BY province, tone
ORDER BY province, total DESC;


-- 5. Tone percentage per province (window function)
SELECT 
    province,
    tone,
    COUNT(*) AS total,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (PARTITION BY province), 1) AS percentage
FROM media_monitoring
GROUP BY province, tone
ORDER BY province, total DESC;


-- 6. Top 10 most active sources
SELECT source_name, source_type, COUNT(*) AS mentions
FROM media_monitoring
WHERE source_name IS NOT NULL
GROUP BY source_name, source_type
ORDER BY mentions DESC
LIMIT 10;


-- 7. Coverage by source type over time
SELECT month, source_type, COUNT(*) AS mentions
FROM media_monitoring
WHERE source_type IS NOT NULL
GROUP BY month, source_type
ORDER BY month, mentions DESC;


-- 8. Negative coverage by source and province
SELECT province, source_name, source_type, COUNT(*) AS negative_mentions
FROM media_monitoring
WHERE tone = 'Negative'
GROUP BY province, source_name, source_type
ORDER BY negative_mentions DESC
LIMIT 15;


-- 9. Language breakdown by province
SELECT province, language, COUNT(*) AS mentions
FROM media_monitoring
WHERE language IS NOT NULL
GROUP BY province, language
ORDER BY province, mentions DESC;


-- 10. Province coverage rank
SELECT 
    province,
    COUNT(*) AS total_mentions,
    RANK() OVER (ORDER BY COUNT(*) DESC) AS coverage_rank
FROM media_monitoring
GROUP BY province;


-- 11. Source share within province
SELECT
    province,
    source_name,
    COUNT(*) AS mentions,
    SUM(COUNT(*)) OVER (PARTITION BY province) AS province_total,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (PARTITION BY province), 1) AS share_pct
FROM media_monitoring
WHERE source_name IS NOT NULL
GROUP BY province, source_name
ORDER BY province, mentions DESC;


-- 12. Running total of mentions by month
SELECT
    month,
    COUNT(*) AS monthly_mentions,
    SUM(COUNT(*)) OVER (ORDER BY month) AS running_total
FROM media_monitoring
GROUP BY month
ORDER BY month;


-- 13. Full province sentiment summary (CTE)
WITH province_summary AS (
    SELECT
        province,
        COUNT(*) AS total_mentions,
        SUM(CASE WHEN tone = 'Positive' THEN 1 ELSE 0 END) AS positive_count,
        SUM(CASE WHEN tone = 'Negative' THEN 1 ELSE 0 END) AS negative_count
    FROM media_monitoring
    GROUP BY province
)
SELECT
    province,
    total_mentions,
    positive_count,
    negative_count,
    ROUND(positive_count * 100.0 / total_mentions, 1) AS positive_pct,
    ROUND(negative_count * 100.0 / total_mentions, 1) AS negative_pct
FROM province_summary
ORDER BY total_mentions DESC;