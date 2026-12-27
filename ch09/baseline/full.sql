WITH numbered AS (
  SELECT *, row_number() OVER (
    PARTITION BY case_id, leg ORDER BY rev DESC, event_id
  ) AS slot
  FROM events
)
SELECT case_id, leg, rev, status, amount_cents
FROM numbered WHERE slot = 1 ORDER BY case_id, leg;
