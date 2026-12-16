CREATE TABLE raw_bookings (
  hotel TEXT, is_canceled INTEGER, lead_time INTEGER,
  arrival_date_year INTEGER, arrival_date_month TEXT,
  arrival_date_week_number INTEGER, arrival_date_day_of_month INTEGER,
  stays_in_weekend_nights INTEGER, stays_in_week_nights INTEGER,
  adults INTEGER, children INTEGER, babies INTEGER,
  meal TEXT, country TEXT, market_segment TEXT, distribution_channel TEXT,
  is_repeated_guest INTEGER, previous_cancellations INTEGER,
  previous_bookings_not_canceled INTEGER,
  reserved_room_type TEXT, assigned_room_type TEXT, booking_changes INTEGER,
  deposit_type TEXT, agent TEXT, company TEXT, days_in_waiting_list INTEGER,
  customer_type TEXT, adr NUMERIC, required_car_parking_spaces INTEGER,
  total_of_special_requests INTEGER,
  reservation_status TEXT, reservation_status_date TEXT,
  booking_id TEXT PRIMARY KEY, guest_id TEXT
);

CREATE TABLE raw_parties (
  party_id TEXT PRIMARY KEY,
  party_kind TEXT,
  full_name TEXT,
  loyalty_tier TEXT,
  home_city TEXT
);

CREATE TABLE stays (
  booking_id TEXT PRIMARY KEY,
  guest_id TEXT,
  arrival_date_year INTEGER,
  arrival_date_month TEXT,
  arrival_date_day_of_month INTEGER,
  nights INTEGER,
  adr NUMERIC,
  room_revenue_usd NUMERIC
);
