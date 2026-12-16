# Data sketch

data/csv/bookings.csv is a frozen 25-row subset of the public Hotel Booking Demand
dataset (November 2016 arrivals; see the repository README.md for provenance). Missing
agent/company values appear as the literal string NULL, as in the source file.

## data/csv/bookings.csv (key columns)
One row per booking. Column names follow the source dataset.

- hotel: Resort Hotel or City Hotel
- is_canceled: 1 if the booking was canceled, 0 otherwise
- arrival_date_year / arrival_date_month / arrival_date_day_of_month: planned arrival (month is the English month name)
- stays_in_weekend_nights, stays_in_week_nights: nights booked
- country: guest country of origin
- market_segment / distribution_channel: how the booking was made (Direct, Online TA, Corporate, ...)
- agent: ID of the travel agency that made the booking (NULL when none)
- company: ID of the company/entity that made the booking or is responsible for paying it (NULL when none)
- customer_type: Transient / Contract / Group / Transient-party
- adr: average daily rate in USD
- reservation_status: Check-Out / Canceled / No-Show
- reservation_status_date: when that status was set
- booking_id: booking reference (extension added for this demo)
- guest_id: references parties.party_id (extension added for this demo; the source dataset anonymizes guests)

The remaining columns follow the source dataset's data dictionary (meal,
deposit_type, previous_cancellations, reserved_room_type, and so on).

## data/csv/parties.csv
One row per party known to the platform. Display names are synthetic; the
source dataset anonymizes companies and agencies as bare IDs.

- party_id: unique party reference
- party_kind: guest, company or agent
- full_name: display name
- loyalty_tier: gold / silver / bronze / none / n/a
- home_city: city on file

## Target
A stays table, and a monthly snapshot of completed stays per party.
