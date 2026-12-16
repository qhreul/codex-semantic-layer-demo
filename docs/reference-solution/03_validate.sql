SELECT s.guest_id,
       p.full_name AS guest_name,
       COUNT(*) AS completed_stays,
       ROUND(SUM(s.room_revenue_usd), 2) AS total_room_revenue_usd
FROM stays s
JOIN raw_parties p ON p.party_id = s.guest_id
WHERE s.arrival_date_year = 2016 AND s.arrival_date_month = 'November'
GROUP BY s.guest_id, p.full_name
ORDER BY completed_stays DESC, s.guest_id;
