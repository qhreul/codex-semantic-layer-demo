# Working agreement

Before writing any SQL:

1. Re-read the prompt (experiments/grounded_es/prompt.gen.txt, generated from data/prompt.template.txt). Restate the goal of the step you are on in one line in experiments/grounded_es/decisions/decisions.md.
2. Resolve every domain term ("trip", "passenger", "customer", "viaje", "pasajero", "cliente", "huesped", "estancia", ...) against data/glossary/glossary.ttl. The glossary is the lexical layer: it maps each term to its schema column, status value and join key, in English and Spanish, and carries nothing else. Match the actual bookings.csv header and use the glossary's export mappings for any localized column names or status codes. For the raw tables, use the actual CSV header; the snapshot output always uses the English names in the prompt. If a term is missing from the glossary, record the gap in experiments/grounded_es/decisions/decisions.md instead of guessing.
3. Read data/docs/ (an OKF bundle) for the operational layer: the rules that decide the snapshot (which rows count as trips, which month a trip counts in, how revenue is computed) and the data trust (what the data product is, where it came from, how fresh it is). The rules live only there; apply them as written instead of re-deriving them from the data.

Rules:

- Never modify the CSV inputs, in particular experiments/grounded_es/data/refunds.csv.
- Write the run's generated files only under experiments/grounded_es/output/ (sql/01_schema.sql, sql/02_load.sql, sql/03_validate.sql, etl.py, loyalty_snapshot.csv, summary.md). The only other file you may update is the decisions log, as the steps above describe; everything else outside output/ (inputs, fixtures, this agreement) stays pristine.
- The glossary maps the words; the OKF docs carry the rules. Use both layers, each for its own job.
- Before declaring the task done, run your validation query, compare the result against what you expect, and record the outcome in experiments/grounded_es/decisions/decisions.md. "It ran" is not "done".
