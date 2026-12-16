---
type: Reference
title: Operational definitions
description: The business-local rules that decide the loyalty snapshot, with their provenance.
tags: [definitions, loyalty, demo]
sources:
  - id: ops-handbook
    resource: internal://loyalty-ops/handbook (synthetic, demo only)
    title: Loyalty operations handbook
    author: "team:loyalty-ops"
    last_modified: "2026-10-01"
  - id: unwto-ttla
    resource: https://w3id.org/ttla/
    title: UNWTO Thesaurus on Tourism and Leisure Activities, SKOS conversion (trilingual en/fr/es)
    author: "org:UNWTO"
    last_modified: "2024-06-01"
generated: { by: "human:demo-author", at: "2026-12-14T00:00:00Z" }
verified: { by: "human:demo-author", at: "2026-12-14T00:00:00Z" }
stale_after: "2027-03-01"
---

# Operational definitions

The glossary ([data/glossary/glossary.ttl](../glossary/glossary.ttl)) is the lexical layer: it maps
each business word to its column, status value or join key, in English and Spanish. This document is
the operational layer: the rules that decide what the loyalty snapshot counts. No public vocabulary
carries them; they are recorded here with their provenance so an agent can see where each rule came
from and when to re-check it.[^ops-handbook] The general tourism terminology the words come from is
sliced from the UNWTO thesaurus.[^unwto-ttla]

1. *Which rows count as trips*: a booking counts only when its reservation_status is `Check-Out`
   (Spanish export: `estado = 'Completado'`). A no-show does not count as a trip, even though it is
   not flagged as canceled: an exclusion filter such as `reservation_status <> 'Canceled'`
   (Spanish: `estado <> 'Cancelado'`) still admits the no-show. Filter positively.
2. *Which month a trip counts in*: loyalty counts the arrival month, not the checkout month. A
   November arrival that checks out in December counts in November.
3. *How revenue is computed*: room revenue is `adr` times nights stayed. `adr` is a nightly rate,
   not a booking total.
4. *Who loyalty aggregates by*: the passenger, the person who travels (`bookings.guest_id` joined
   to `parties.party_id`; Spanish export: `bookings.id_huesped`). Never aggregate by who paid or
   arranged the booking (`bookings.company`, `bookings.agent`; Spanish: `empresa`, `agencia`).
   Company 233 (Windy City Consulting) is the classic case in this slice: it paid for 5 November
   bookings and its travelers check out as separate guests.
5. *What the monthly snapshot shows*: trips per passenger for one calendar month, with the
   passenger's name, trip count and total room revenue, ordered from most to fewest trips.

[^unwto-ttla]: See the `unwto-ttla` entry under `sources` in the frontmatter.
[^ops-handbook]: See the `ops-handbook` entry under `sources` in the frontmatter.
