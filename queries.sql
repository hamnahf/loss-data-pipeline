-- Each query starts with "-- name: ..." so pipeline.py can run them by name.

-- name: total_by_country
SELECT country,
       COUNT(*)                        AS claims,
       ROUND(SUM(loss_amount_eur), 0)  AS total_loss_eur,
       ROUND(AVG(loss_amount_eur), 0)  AS average_loss_eur
FROM losses
GROUP BY country
ORDER BY total_loss_eur DESC;

-- name: total_by_line
SELECT line_of_business,
       COUNT(*)                        AS claims,
       ROUND(SUM(loss_amount_eur), 0)  AS total_loss_eur
FROM losses
GROUP BY line_of_business
ORDER BY total_loss_eur DESC;

-- name: losses_per_year
SELECT STRFTIME('%Y', loss_date)       AS year,
       COUNT(*)                        AS claims,
       ROUND(SUM(loss_amount_eur), 0)  AS total_loss_eur
FROM losses
GROUP BY year
ORDER BY year;

-- name: ten_largest_losses
SELECT claim_id, country, line_of_business, loss_date,
       ROUND(loss_amount_eur, 0) AS loss_amount_eur
FROM losses
ORDER BY loss_amount_eur DESC
LIMIT 10;

-- name: issues_summary
SELECT problem, COUNT(*) AS rows_rejected
FROM data_issues
GROUP BY problem
ORDER BY rows_rejected DESC;
