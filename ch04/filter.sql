SELECT leg, amount_cents
FROM records
WHERE status = 'settled'
ORDER BY leg
