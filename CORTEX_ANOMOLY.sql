CREATE OR REPLACE VIEW ANOMALY_DETECTION AS
WITH stats AS (
    SELECT
        AVG(amount)    AS avg_amount,
        STDDEV(amount) AS std_amount
    FROM SALES_ORDERS
),
scored AS (
    SELECT
        o.*,
        s.avg_amount,
        s.std_amount,
        -- Z-Score: how many std deviations from the mean?
        ABS(o.amount - s.avg_amount) / NULLIF(s.std_amount, 0) AS z_score
    FROM SALES_ORDERS o
    CROSS JOIN stats s
)
SELECT
    order_id,
    product_name,
    amount,
    ROUND(avg_amount, 2)   AS avg_order_amount,
    ROUND(z_score, 2)      AS z_score,
    CASE
        WHEN z_score > 2 THEN '🔴 ANOMALY'
        WHEN z_score > 1 THEN '🟡 WATCH'
        ELSE                  '🟢 NORMAL'
    END AS status_flag
FROM scored
ORDER BY z_score DESC;

--Run this to see anomalies
SELECT * FROM ANOMALY_DETECTION;