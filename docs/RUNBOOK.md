-- The Python ETL imports both CSVs before this SQL runs.
INSERT INTO stays
SELECT booking_id,
       guest_id,
       arrival_date_year,
       arrival_date_month,
       arrival_date_day_of_month,
       stays_in_weekend_nights + stays_in_week_nights AS nights,
       adr,
       ROUND(adr * (stays_in_weekend_nights + stays_in_week_nights), 2) AS room_revenue_usd
FROM raw_bookings
WHERE reservation_status = 'Check-Out';
