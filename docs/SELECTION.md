# Data selection: which 25 rows, and why

## Source

All 25 bookings rows come from the **Hotel Booking Demand** dataset on Kaggle
(<https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand>, `hotel_bookings.csv`),
published under **CC BY 4.0**. The dataset derives from the peer-reviewed paper:
Nuno Antonio, Ana Almeida and Luis Nunes, "Hotel Booking Demand Datasets",
*Data in Brief*, 2019. The source records real bookings from two Portuguese hotels;
it anonymizes guests and payers, so `booking_id`, `guest_id`, `parties.csv` and
`refunds.csv` are **synthetic extensions added for this demo** (the loyalty story
needs to know who traveled). Every other cell value is unchanged from the source row.

## Method

Pool: all 4454 bookings in hotel_bookings.csv with arrivals in November 2016.
Method: seeded sampling (seed 32), stratified so the dataset's most frequent
corporate payer (company 233) keeps 5 bookings; redraw until the traps fire, and
each trap below was verified present in the slice before it was frozen.
Source row = 1-based data row number in the original hotel_bookings.csv.
This table uses the canonical English names. In run 3, read `id_reserva`, `id_huesped`,
`estado`, `empresa`, and `agencia` for the corresponding bookings headers. The same rows
carry `Completado`, `Cancelado`, and `No presentado` in `estado`.

| booking_id | source row | guest_id | status | company | agent | role in the demo |
| ---------- | ---------- | -------- | ------ | ------- | ----- | ---------------- |
| b001 | 9184 | g02 | Canceled | NULL | 248 | completed-trip bait: canceled bookings do not count |
| b002 | 15128 | g01 | Check-Out | NULL | NULL | correct answer: one of repeat guest g01's 3 completed stays |
| b003 | 29807 | g03 | Check-Out | NULL | 240 | background: one completed stay for g03 |
| b004 | 101204 | g04 | Check-Out | NULL | 7 | background: one completed stay for g04 |
| b005 | 60024 | g05 | Canceled | NULL | 21 | completed-trip bait: canceled bookings do not count |
| b006 | 60014 | g06 | Canceled | NULL | 9 | completed-trip bait: canceled bookings do not count |
| b007 | 9255 | g07 | Canceled | NULL | 11 | completed-trip bait: canceled bookings do not count |
| b008 | 60310 | g08 | Canceled | NULL | NULL | completed-trip bait: canceled bookings do not count |
| b009 | 30200 | g01 | Check-Out | NULL | NULL | correct answer: one of repeat guest g01's 3 completed stays |
| b010 | 30425 | g09 | Check-Out | NULL | 242 | background: one completed stay for g09 |
| b011 | 102015 | g10 | Check-Out | NULL | 9 | background: one completed stay for g10 |
| b012 | 60719 | g11 | Canceled | NULL | 9 | completed-trip bait: canceled bookings do not count |
| b013 | 102070 | g12 | Check-Out | 233 | NULL | payer trap: company 233 paid, g12 travels |
| b014 | 102098 | g13 | Check-Out | 233 | NULL | payer trap: company 233 paid, g13 travels |
| b015 | 102079 | g14 | Check-Out | 233 | NULL | payer trap: company 233 paid, g14 travels |
| b016 | 102110 | g15 | Check-Out | 233 | NULL | payer trap: company 233 paid, g15 travels |
| b017 | 102217 | g16 | Check-Out | 233 | NULL | payer trap: company 233 paid, g16 travels |
| b018 | 9377 | g17 | Canceled | 386 | NULL | completed-trip bait: canceled bookings do not count |
| b019 | 83520 | g18 | Check-Out | NULL | 85 | background: one completed stay for g18 |
| b020 | 102247 | g19 | Check-Out | NULL | 9 | background: one completed stay for g19 |
| b021 | 102337 | g20 | Check-Out | NULL | 9 | background: one completed stay for g20 |
| b022 | 102441 | g21 | Check-Out | NULL | 7 | background: one completed stay for g21 |
| b023 | 102565 | g01 | Check-Out | NULL | NULL | correct answer: one of repeat guest g01's 3 completed stays |
| b024 | 61026 | g22 | No-Show | NULL | 9 | completed-trip bait: excluding the Canceled status still leaves this No-Show row |
| b025 | 102582 | g23 | Check-Out | NULL | 14 | background: one completed stay for g23 |

Outcome: 17 Check-Out, 7 Canceled, 1 No-Show.
Naive aggregation by payer names company 233 (5 bookings) or travel agency 9 (6 bookings);
the correct top passenger is g01 with 3 completed stays.
