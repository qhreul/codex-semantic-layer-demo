---
type: Metric
title: Monthly loyalty snapshot
description: Definition, provenance and freshness for the completed-stays-per-guest monthly snapshot.
tags: [loyalty, travel, demo]
sources:
  - id: unwto-ttla
    resource: https://w3id.org/ttla/
    title: UNWTO Thesaurus on Tourism and Leisure Activities, SKOS conversion (trilingual en/fr/es)
    author: "org:UNWTO"
    last_modified: "2024-06-01"
  - id: hotel-booking-demand
    resource: https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand
    title: Hotel Booking Demand dataset (CC BY 4.0; Antonio, Almeida & Nunes, Data in Brief 2019)
    author: "org:kaggle-community"
    last_modified: "2020-02-11"
  - id: ops-handbook
    resource: internal://loyalty-ops/handbook (synthetic, demo only)
    title: Loyalty operations handbook
    author: "team:loyalty-ops"
    last_modified: "2026-10-01"
generated: { by: "human:demo-author", at: "2026-12-14T00:00:00Z" }
verified: { by: "human:demo-author", at: "2026-12-14T00:00:00Z" }
stale_after: "2027-03-01"
---

# Monthly loyalty snapshot

The snapshot answers one stakeholder question: "los viajes completados por pasajero" for a calendar month.

The input data is a frozen 25-row slice of the Hotel Booking Demand dataset [^hotel-booking-demand] (November 2016 arrivals, sampling seed 32), extended with booking_id and guest_id because the source anonymizes guests.

What it counts:

- A *completed trip* is a booking that reached reservation_status `Check-Out`.[^ops-handbook] The source dataset defines the status values and the UNWTO thesaurus supplies the general, multilingual trip terminology [^unwto-ttla]; neither says which status "counts" for loyalty. That rule is operational and exists only in this business. In this slice, 7 canceled rows and 1 no-show row bait the misread (a filter excluding only the canceled status still includes the no-show).
- The *passenger* is the person who travels (`bookings.guest_id`). The *customer* is who arranged or paid (`bookings.company`, `bookings.agent`). Company 233 paid for 5 November bookings in this slice and its travelers check out as separate guests, so aggregating by customer silently misattributes loyalty.[^ops-handbook]

Freshness: these definitions were last reviewed on 2026-10-01 and go stale on 2027-03-01 (see `stale_after` in the frontmatter). If this document is stale, re-confirm with loyalty ops before trusting it.

[^unwto-ttla]: See the `unwto-ttla` entry under `sources` in the frontmatter.
[^hotel-booking-demand]: See the `hotel-booking-demand` entry under `sources` in the frontmatter.
[^ops-handbook]: See the `ops-handbook` entry under `sources` in the frontmatter.
