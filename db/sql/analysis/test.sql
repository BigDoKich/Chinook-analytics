SELECT
    DATE_TRUNC('month', i.invoice_date)::date AS month,
    i.invoice_id,
    i.total,
    COUNT(il.invoice_line_id) AS positions
FROM invoice AS i
JOIN invoice_line AS il
    ON i.invoice_id = il.invoice_id
WHERE i.invoice_date >= '2021-01-01'
  AND i.invoice_date < '2022-01-01'
GROUP BY
    DATE_TRUNC('month', i.invoice_date),
    i.invoice_id,
    i.total
ORDER BY month, i.invoice_id;