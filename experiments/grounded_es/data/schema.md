# Data sketch

experiments/grounded_es/data/bookings.csv is a frozen 25-row subset of the public Hotel
Booking Demand dataset (November 2016 arrivals; see the experiment README at
experiments/grounded_es/README.md for provenance). Missing values in `agencia` and `empresa` appear as the literal string NULL, as in the source file.

## experiments/grounded_es/data/bookings.csv (key columns)
One row per booking. This arm uses Spanish column names and status codes. Other cell values are unchanged.

- tipo_de_hotel: Resort Hotel or City Hotel
- fue_cancelada: 1 if the booking was canceled, 0 otherwise
- anio_de_llegada / mes_de_llegada / dia_del_mes_de_llegada: planned arrival (month is the English month name)
- noches_de_fin_de_semana, noches_entre_semana: nights booked
- pais: guest country of origin
- segmento_de_mercado / canal_de_distribucion: how the booking was made (Direct, Online TA, Corporate, ...)
- agencia: ID of the travel agency that made the booking (NULL when none)
- empresa: ID of the company/entity that made the booking or is responsible for paying it (NULL when none)
- tipo_de_cliente: Transient / Contract / Group / Transient-party
- tarifa_media_diaria: average daily rate in USD
- estado: Completado / Cancelado / No presentado
- fecha_del_estado: when that status was set
- id_reserva: booking reference (extension added for this demo)
- id_huesped: references parties.party_id (extension added for this demo; the source dataset anonymizes guests)

For the other columns and for matching English names mentioned in the prompt or docs,
use the bookings export mappings in `data/glossary/glossary.ttl`.

## experiments/grounded_es/data/parties.csv
One row per party known to the platform. Display names are synthetic; the
source dataset anonymizes companies and agencies as bare IDs.

- party_id: unique party reference
- party_kind: guest, company or agent
- full_name: display name
- loyalty_tier: gold / silver / bronze / none / n/a
- home_city: city on file

## Target
A stays table, and a monthly snapshot of completed stays per party.
