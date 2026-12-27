SELECT station, count(*) AS records, count(reading) AS measured,
       sum(reading) AS total
FROM records
GROUP BY station
ORDER BY station
