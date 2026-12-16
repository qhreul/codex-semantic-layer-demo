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

The snapshot answers one stakeholder question: trips per passenger for a calendar month, with the
passenger's name, trip count and total room revenue, ordered from most to fewest trips.

The input data is a frozen 25-row slice of the Hotel Booking Demand dataset [^hotel-booking-demand] (November 2016 arrivals, sampling seed 32), extended with booking_id and guest_id because the source anonymizes guests.

The words come from the glossary: the UNWTO thesaurus supplies the general, multilingual trip
terminology [^unwto-ttla], and the local mappings tie "trip" and "passenger" to this schema. Neither
the thesaurus nor the source dataset says which rows count, which month a trip counts in, or how
revenue is computed: those rules are operational and exist only in this business. They live in
[operational-definitions.md](operational-definitions.md).[^ops-handbook] In this slice, 7 canceled
rows and 1 no-show row bait the misread, and company 233 paid for 5 November bookings that its
travelers took as separate guests.

Freshness: these definitions were last reviewed on 2026-10-01 and go stale on 2027-03-01 (see `stale_after` in the frontmatter). If this document is stale, re-confirm with loyalty ops before trusting it.

[^unwto-ttla]: See the `unwto-ttla` entry under `sources` in the frontmatter.
[^hotel-booking-demand]: See the `hotel-booking-demand` entry under `sources` in the frontmatter.
[^ops-handbook]: See the `ops-handbook` entry under `sources` in the frontmatter.
