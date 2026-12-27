SELECT order_id, count(*) AS legs, sum(amount_cents) AS cents
FROM records
WHERE status = 'settled'
GROUP BY order_id
ORDER BY order_id
