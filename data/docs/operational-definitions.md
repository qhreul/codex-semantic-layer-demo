---
type: Reference
title: Operational definitions behind the glossary
description: The business-local rules that public vocabularies do not carry, with their provenance.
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

# Operational definitions behind the glossary

The glossary (glossary/glossary.ttl) slices its general terms and multilingual labels from the
UNWTO thesaurus.[^unwto-ttla] The rules below are the part no public vocabulary carries; they are
recorded here with their provenance so an agent can see where each one came from and when to
re-check it.[^ops-handbook]

1. *Completed trip*: a booking whose reservation_status is `Check-Out`. Canceled and No-Show
   bookings never count, even when money changed hands.
2. *Passenger*: the person who travels (`bookings.guest_id`). Loyalty aggregates by passenger,
   never by who paid or arranged the booking.
3. *Customer*: the party that arranged or paid (`bookings.company`, `bookings.agent`). A corporate
   customer can pay for many trips it never takes; aggregating loyalty by customer misattributes it.
4. *Monthly snapshot*: completed trips per passenger for one calendar month, with the passenger's
   name and total room revenue (adr times nights), ordered from most to fewest trips.

[^unwto-ttla]: See the `unwto-ttla` entry under `sources` in the frontmatter.
[^ops-handbook]: See the `ops-handbook` entry under `sources` in the frontmatter.
