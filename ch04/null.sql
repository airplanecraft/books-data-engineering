SELECT station, reading
FROM records
WHERE reading IS NULL
ORDER BY station
