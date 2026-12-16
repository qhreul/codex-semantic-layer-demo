# Glossary provenance

`glossary.ttl` is the task-sized SKOS glossary the grounded experiments resolve
domain terms against. This file records where each part comes from.

## Source: UNWTO TTLA

The general tourism terms are sliced from the **UNWTO Thesaurus on Tourism and
Leisure Activities (TTLA)**, in its SKOS conversion:

- Concept scheme: <https://w3id.org/ttla/> (trilingual `skos:prefLabel`s in
  English, French and Spanish)
- Conversion described in CEUR-WS Vol-2044, paper 15:
  <https://ceur-ws.org/Vol-2044/paper15/paper15.html>

Concepts taken from it, under `demo:glossary` and each carrying
`dcterms:source ttla:`:

- `demo:completed-trip` ("trip", "viaje", "stay", "estancia")
- `demo:passenger` ("guest", "huesped", "traveler", "viajero")
- `demo:customer` ("company", "empresa", the paying or arranging party)
- `demo:booking` ("reservation", "reserva")

**Caveat:** the individual `w3id.org/ttla` concept IRIs did not resolve when
this glossary was authored, so each sliced concept cites the scheme
(`dcterms:source ttla:`) rather than exact concept IRIs.

## Demo-local extensions

Everything that decides the task is a local extension on top of the TTLA slice;
no public vocabulary carries these operational definitions:

- "trip" means `reservation_status = 'Check-Out'` (Spanish export:
  `estado = 'Completado'`) only. Canceled and No-Show bookings never count.
- Loyalty aggregates by the **passenger** (`bookings.guest_id`, Spanish
  `bookings.id_huesped`, joined to `parties.party_id`), never by the paying or
  arranging company (`company`/`agent`, Spanish `empresa`/`agencia`).
- The annotation properties `demo:mapsTo`, `demo:joinKey` and their localized
  variants, plus the `skos:scopeNote`s that record the rules.
- The whole `demo:bookings-export` scheme: the English-to-Spanish column and
  status mappings for the two bookings exports. This is local CSV encoding,
  not a change to the business rules.

Rule of thumb: import what exists, define what doesn't.
