SELECT reading_id, observed_on, station, depth_cm,
       strftime(observed_on, '%Y-%m') AS month
FROM readings
