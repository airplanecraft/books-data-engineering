SELECT o.order_id, o.requested_cents,
       count(*) AS joined_rows,
       count(r.leg) AS settled_legs,
       coalesce(sum(r.amount_cents), 0) AS settled_cents
FROM orders AS o
LEFT JOIN receipts AS r
  ON o.order_id = r.order_id AND r.status = 'settled'
GROUP BY o.order_id, o.requested_cents
ORDER BY o.order_id
