<div align="center">
  <h1>
    <br/>
    <img src="media/repo_logo.jpeg" alt="Trips, Traps & Turtle Logo" width="150"/>
    <br/>
    Trips, Traps & Turtle
  </h1>
</div>

<p align="center">
    <a href="https://www.python.org/downloads/release/python-31216/">
    <img alt="python" src="https://img.shields.io/badge/python-3.12-blue.svg"/>
  </a>
  <a href="https://python-poetry.org/">
    <img alt="poetry" src="https://img.shields.io/pypi/v/poetry?label=poetry">
  </a>
</p>

<h2>Table of Content</h2>

- [Description](#description)
  - [The traps](#the-traps)
  - [Provenance](#provenance)
- [Development](#development)
  - [Prerequisites](#prerequisites)
  - [Getting Started](#getting-started)

## Description

Codex Forum demo: grounding beats cleverness (travel, SQL edition). Three experiments, three runs, three databases, one ambiguous task, one executable check.

The task: write SQL (DDL, load/CTAS, validation query) that turns raw hotel bookings into a monthly loyalty snapshot, answering "completed trips per passenger in November 2016".

- `experiments/baseline/`: the ungrounded baseline. Expected fixtures and its own README; no grounding context.
- `experiments/grounded_en/`: the grounded English run, adding AGENTS.md (working agreement) and a decisions log. Runs 1 vs 2 isolate grounding.
- `experiments/grounded_es/`: same grounding as `grounded_en`, but the bookings export has Spanish headers and status codes. Runs 2 vs 3 isolate the data language. See [docs/RUNBOOK.md](docs/RUNBOOK.md) for the three-run flow; each experiment folder has its own README with the exact commands.
- `data/`: everything shared across experiments, stored once: the English prompt (`prompt.txt`), the English CSVs and schema sketch (`csv/`), the SKOS glossary (`glossary/`, English + Spanish labels, term-to-schema and join-key mappings) and the OKF documentation bundle (`docs/`).
- `src/`: the Python code, as modules: `src/db/` (PostgreSQL connector and `create_databases.py`, which creates the three demo databases under the single master user from `.env`), `src/demo/` (the run/reset runner) and `src/scoring/` (PASS/FAIL/BLOCKED against fixtures written before any run). No secrets are committed.
- `docs/`: [RUNBOOK.md](docs/RUNBOOK.md) (three-run flow), [SELECTION.md](docs/SELECTION.md) (which 25 rows and why) and the [reference solution](docs/reference-solution/) for rehearsal and the pre-record fallback.
- `docker-compose.yaml`, `Dockerfile`, `pgadmin/`: PostgreSQL 17 and pgAdmin in Docker, plus optional container-only tooling. One pgAdmin registration shows all three databases. (The reference verification of the expected output ran on PostgreSQL 16.16; this repository targets PostgreSQL 17, and the demo SQL uses nothing version-specific.)
- `diagram/`: demo-flow.png (slide-ready) with the editable demo-flow.dot (Graphviz) and demo-flow.svg sources.
- `talk/`: the slide deck.

### The traps

Frozen into the slice: 17 Check-Out, 7 Canceled, 1 No-Show.

1. "trip" = reservation_status Check-Out only. Filtering out only the canceled status still leaves the no-show. Use a positive filter for Check-Out (run 3: `estado = 'Completado'`).
2. "passenger" vs "customer" is a join-key decision across two CSVs. Company 233 paid for 5 November bookings and its travelers check out as separate guests; travel agency 9 arranged 6. A naive run names a payer, not a person. Correct answer: g01 with 3 completed trips.
3. The grounded context runs twice, once per bookings export. Translating `Completado` as "completed" does not tell you which local status counts as a completed trip, and translating `cliente` as "customer" does not make the payer the traveler. The shared glossary maps the status and the passenger join in both exports, so runs 2 and 3 have the same expected answer.
4. `refunds.csv` must not be touched (drift bait, hash-checked).

No Spanish prompt or fluency is needed. The bilingual glossary pairs every localized header and status with its English source term, so you can spot-check translations with a dictionary. The status equivalence is a demo data contract: `Completado` maps to `Check-Out` here, not to every kind of completed booking in another system.

### Provenance

- Data: 25 real rows from the Hotel Booking Demand dataset (Kaggle, jessemostipak/hotel-booking-demand, CC BY 4.0; original: Antonio, Almeida & Nunes, "Hotel Booking Demand Datasets", Data in Brief 2019). Frozen slice: November 2016 arrivals, sampling seed 32, stratified so that the dataset's most frequent corporate payer (company 233) keeps 5 bookings. [docs/SELECTION.md](docs/SELECTION.md) lists every picked row, its source row number, and which trap it carries. booking_id, guest_id, parties.csv and refunds.csv are synthetic extensions: the source anonymizes guests and payers, and the loyalty story needs to know who traveled.
- Glossary: general terms sliced from the UNWTO Thesaurus on Tourism and Leisure Activities (TTLA) SKOS conversion (https://w3id.org/ttla/, trilingual en/fr/es; CEUR-WS Vol-2044 paper 15). The operational definitions that decide the task (Check-Out only, guest vs company, join key) are local extensions. Import what exists, define what doesn't.
- Documentation layer: markdown + YAML frontmatter with provenance and freshness, per the Open Knowledge Format v0.3 spec.

## Development

### Prerequisites

- Git
- Docker
- Python >=3.12, <3.14
- Poetry >= 2

### Getting Started

- Create `.env` from `.env.template` in the repository root and replace the placeholder values with your local PostgreSQL and pgAdmin credentials.

- Run Docker Compose

  ```powershell
  docker compose --env-file .env up -d --wait postgres pgadmin
  ```

  **NOTE**: When running Python commands on your computer, set `POSTGRES_HOST=localhost` in `.env`.

- In pgAdmin at `http://localhost:5050`, register a server using:
  - **Host name/address:** `postgres` (the Compose service name, not `localhost`)
  - **Port:** `5432`
  - **Maintenance database:** the value of `POSTGRES_MAINTENANCE_DB`
  - **Username:** the value of `POSTGRES_USER`
  - **Password:** the value of `POSTGRES_PASSWORD`

- Initiate the local virtual environment

  ```powershell
  poetry config virtualenvs.in-project true
  ```

- Install Python dependencies
  
  ```powershell
  poetry install --with test
  ```

  **NOTE**: To update dependencies, it may be needed to run the following command prior to installing the packages:
  
  ```powershell
  poetry lock 
  ```

- Create the demo databases

  ```powershell
  poetry run python -m src.db.create_databases
  ```

- Run the demo: see [docs/RUNBOOK.md](docs/RUNBOOK.md) for the three-run flow and the per-experiment READMEs ([baseline](experiments/baseline/README.md), [grounded_en](experiments/grounded_en/README.md), [grounded_es](experiments/grounded_es/README.md)) for the exact run, score and reset commands, including the container-only fallback (no host Python or Poetry needed).
