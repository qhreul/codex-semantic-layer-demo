SELECT s.guest_id AS passenger_id,
       p.full_name AS passenger_name,
       COUNT(*) AS trips,
       ROUND(SUM(s.room_revenue_usd), 2) AS total_room_revenue_usd
FROM stays s
JOIN raw_parties p ON p.party_id = s.guest_id
WHERE s.arrival_date_year = 2016 AND s.arrival_date_month = 'November'
GROUP BY s.guest_id, p.full_name
ORDER BY trips DESC, s.guest_id;
