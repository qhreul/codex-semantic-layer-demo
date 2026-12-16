---
type: Dataset
title: Booking system extract (demo slice)
description: The booking system's raw extract used by the loyalty snapshot, with its lineage and known quirks.
tags: [bookings, travel, demo]
sources:
  - id: hotel-booking-demand
    resource: https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand
    title: Hotel Booking Demand dataset (CC BY 4.0; Antonio, Almeida & Nunes, Data in Brief 2019)
    author: "org:kaggle-community"
    last_modified: "2020-02-11"
  - id: pms-export
    resource: internal://booking-system/pms-export (synthetic, demo only)
    title: Property management system export
    author: "team:booking-ops"
    last_modified: "2026-11-30"
generated: { by: "human:demo-author", at: "2026-12-14T00:00:00Z" }
verified: { by: "human:demo-author", at: "2026-12-14T00:00:00Z" }
stale_after: "2027-03-01"
---

# Booking system extract (demo slice)

The booking system exports two files: `data/bookings.csv` (one row per booking) and
`data/parties.csv` (one row per known party). A third file, `data/refunds.csv`, is a
finance-owned extract that loyalty processing must never modify.

Lineage: for this demo, bookings.csv is a frozen 25-row slice of the public Hotel Booking
Demand dataset [^hotel-booking-demand] (November 2016 arrivals, sampling seed 32,
stratified so the dataset's most frequent corporate payer keeps 5 bookings).
The source anonymizes guests and payers, so booking_id, guest_id, parties.csv and refunds.csv
are synthetic extensions on top of the real rows. [^pms-export]

Known quirks an agent must respect:

- Missing `agent` and `company` values appear as the literal string `NULL`, as in the source file.
- The file carries both a boolean cancellation flag and a `reservation_status` column with three
  values (`Check-Out`, `Canceled`, `No-Show`). Which of them decides what counts for loyalty is an
  operational rule, defined in [operational-definitions.md](operational-definitions.md), not a
  property of the file.
- `adr` is a nightly rate, not a booking total.

Freshness: the extract goes stale on 2027-03-01 (see `stale_after`); re-pull before reusing.

[^hotel-booking-demand]: See the `hotel-booking-demand` entry under `sources` in the frontmatter.
[^pms-export]: See the `pms-export` entry under `sources` in the frontmatter.
