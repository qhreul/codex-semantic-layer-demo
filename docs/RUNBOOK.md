# Runbook: live demo, three runs (~9 minutes)

Windows, Codex chat in VS Code, PostgreSQL 17 and pgAdmin in Docker Desktop (Linux containers). Run the generated Python ETL and scorer on the host with Poetry, or use the container-only commands below. You don't need the Codex CLI. (The reference verification of the expected output ran on PostgreSQL 16.16; this repo targets PostgreSQL 17 by choice, and the demo SQL uses nothing version-specific.)

The demo is three runs over three VS Code windows, one per experiment. Each experiment has its own folder under `experiments/` and its own PostgreSQL database, so all three windows are ready to run at once and no reset or prompt swap is needed between runs. Inputs shared across experiments (the English CSVs, the canonical prompt template, the glossary, the OKF docs) live once under `data/`. Everything a run generates lives under `experiments/<experiment>/output/` (the SQL files, etl.py, the exported loyalty_snapshot.csv and summary.md), and `output/` is gitignored, so the committed code and inputs stay separate from generated artifacts and nothing generated can be committed.

The prompt has one source of truth: `data/prompt.template.txt`. `src/demo/make_prompt.py` renders it once per experiment into `experiments/<experiment>/prompt.gen.txt` (gitignored), filling only the per-experiment variables: experiment name, data paths, database name and a note on the language of the bookings export. `python -m src.demo.make_prompt --check` proves the three rendered prompts are identical apart from those placeholder values, which is the same-prompt guarantee the comparisons rely on.

| Run | Experiment | Prompt | Bookings export | Context | Database | What it isolates |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `experiments/baseline` | English | English (shared `data/csv/`) | None | `travel_baseline` | Baseline: no grounding |
| 2 | `experiments/grounded_en` | Same English | English (shared `data/csv/`) | AGENTS.md + SKOS glossary + OKF docs | `travel_grounded_en` | Run 1 vs 2: grounding |
| 3 | `experiments/grounded_es` | Same English | Spanish headers and status codes (own `data/`) | Same bilingual context as run 2 | `travel_grounded_es` | Run 2 vs 3: data language; run 1 vs 3: both |

Each experiment folder has its own README with the exact run, score and reset commands: [baseline](../experiments/baseline/README.md), [grounded_en](../experiments/grounded_en/README.md), [grounded_es](../experiments/grounded_es/README.md).

Expected outcomes: all three runs get the same prompt, "trips per passenger in November 2016", with the definitions stripped out. The bare arm still sees the schema sketch (column names, the status values `Check-Out` / `Canceled` / `No-Show`, the `guest_id` foreign-key note) and the 25 raw rows, so the plausible misreads are filtering out only `Canceled`, which still admits the no-show (18 rows instead of 17), and aggregating by `company` or `agent`, which names company 233 (5 paid bookings, zero travel) instead of guest g01. Run 1 typically fails on one of those, but the baseline MAY pass: current models infer a lot from a small CSV. If it passes, the contrast becomes provenance, not the final CSV: put the two runs' SQL side by side and ask which one you can audit. Runs 2 and 3 have the same expected English output: in run 2 the glossary maps the request's terms to `reservation_status = 'Check-Out'` and the `guest_id` join, and the OKF docs supply the operational rules (arrival month counts, a no-show never counts, revenue is adr times nights); in run 3 the glossary maps to `estado = 'Completado'` and the `id_huesped` join under the same rules. `parties.csv` and `refunds.csv` are unchanged. Report the measured result, not a promised PASS.

## Before the meetup

1. Start Docker Desktop. In PowerShell at the repository root, start the database and browser UI:

   ```powershell
   docker compose --env-file .env up -d --wait postgres pgadmin
   ```

   The first run downloads images; do it while online before the meetup. Both ports are bound to the host loopback only. If local port 5432 is taken, change `POSTGRES_PORT` in `.env` (for example to `55432`): Compose publishes that port and the Python runner reads the same `.env`, so nothing else changes. The pgAdmin connection always uses internal port `5432`. If port 5050 is taken, change only the host side of `127.0.0.1:5050:80` in `docker-compose.yaml` and open that port in the browser.

2. For host ETL/scoring, install Python 3.12 or 3.13 and Poetry 2.2+ (2.x). In the repository root, install dependencies and create the three demo databases under the master user (safe to re-run; existing databases are left untouched):

   ```powershell
   poetry install
   poetry run python -m src.db.create_databases
   poetry run python -m src.demo.make_prompt --all
   poetry run python -m src.demo.make_prompt --check
   poetry run python -m src.demo.run_sql versions grounded_en
   ```

   **Container-only fallback:** instead of installing host Python or Poetry, run `docker compose --profile tooling build` from the root before the meetup, create the databases with `docker compose run --rm -T --entrypoint "python -m src.db.create_databases" baseline-tools`, generate the three prompts with `docker compose run --rm -T baseline-tools prompt`, `docker compose run --rm -T grounded_en-tools prompt` and `docker compose run --rm -T grounded_es-tools prompt` (plus `docker compose run --rm -T --entrypoint "python -m src.demo.make_prompt" baseline-tools --check` to verify them), then `docker compose run --rm -T baseline-tools versions`. On Linux, if your user isn't UID/GID 1000, first run `export TRAVEL_UID="$(id -u)" TRAVEL_GID="$(id -g)"` before using tooling services so you own the generated files.

3. **Set up pgAdmin.** Open [http://localhost:5050](http://localhost:5050) and sign in with the `PGADMIN_EMAIL` / `PGADMIN_PASSWORD` from `.env`. The first boot imports one entry, **Travel Demo**, registered with maintenance database `postgres`. Click it and supply the `POSTGRES_PASSWORD` from `.env` when asked (check **Save password** to skip this next time): the single master user sees all three demo databases under one server, which is what you show during the demo. If the entry is missing, right-click **Servers > Register > Server**. In **General**, set the name to `Travel Demo`. In **Connection**, enter host `postgres` (the Compose service name, not `localhost`: pgAdmin reaches the database over Compose's internal network), port `5432`, maintenance database `postgres`, and the master username and password from `.env`. If you changed `POSTGRES_USER` from the default `postgres`, also update `Username` in `pgadmin/servers.json`.

4. Confirm the three generated prompts are what you paste, unchanged, one per window: `experiments/baseline/prompt.gen.txt`, `experiments/grounded_en/prompt.gen.txt` and `experiments/grounded_es/prompt.gen.txt`, rendered from the single `data/prompt.template.txt` in step 2 and verified identical apart from the placeholder values by `--check`. You can verify the Spanish headers and status labels with a dictionary by comparing them to the English pairs in `data/glossary/glossary.ttl`. You don't need Spanish fluency or a Spanish script. Rehearse once using the [reference solution](reference-solution/README.md). After running it, expand **Databases > travel_grounded_en > Schemas > demo > Tables** in pgAdmin. Refresh the schema or table node if it was open before the run. To demo the SQL, open **Query Tool** on `travel_grounded_en`, run `SET search_path TO demo;` in that tab, then open or paste `experiments/grounded_en/output/sql/03_validate.sql` and execute it. The top result should be `g01`, Ada Okafor, 3 stays, $591. Reset from the root after rehearsing:

   ```powershell
   poetry run python -m src.demo.run_sql reset baseline
   poetry run python -m src.demo.run_sql reset grounded_en
   poetry run python -m src.demo.run_sql reset grounded_es
   ```

   For the container-only path, replace those three commands with `docker compose run --rm -T baseline-tools reset`, `docker compose run --rm -T grounded_en-tools reset` and `docker compose run --rm -T grounded_es-tools reset`. Reset removes the whole generated `output/` folder and that experiment's database schema only. It leaves inputs, fixtures, the prompt template and generated prompts, and the pgAdmin registration intact.

5. Install/sign in to the Codex extension. Open **File > Open Folder** in three VS Code windows, all three on the repository root. Open a new Codex chat and PowerShell terminal in each; use the same model and permissions. Each chat runs one experiment: the grounded experiments carry their own `AGENTS.md` under `experiments/grounded_en/` and `experiments/grounded_es/`, which applies when Codex works in that folder. Keep the fixtures and the reference solution off screen and out of the agent's context.

## Live run

The detailed steps for each run, including the exact commands and expected outcome, are in the experiment READMEs: [baseline](../experiments/baseline/README.md), [grounded_en](../experiments/grounded_en/README.md), [grounded_es](../experiments/grounded_es/README.md). The flow:

1. (0:00) Show the three-run table above. All three windows are already open on the repository root, each chat with its own experiment name in the pasted prompt. The grounded experiments add `AGENTS.md`, the shared glossary, the OKF docs and a decisions log; the same grounding is used in both. Only the language of the bookings headers and status codes changes; each schema sketch matches its export.
2. (0:30) **Run 1, baseline.** Paste `experiments/baseline/prompt.gen.txt`, then score (~2 min). A wrong guess at "trip" (no-show counted) or "passenger" (payer named) should fail. An ungrounded guess can still be right; report the actual result. BLOCKED means there's no output to score.
3. (2:30) **Run 2, grounded_en.** Paste `experiments/grounded_en/prompt.gen.txt` (same template, same wording as run 1 apart from the experiment variables), then score (~2 min). Expect three PASS lines.
4. (4:30) **Run 3, grounded_es.** Paste `experiments/grounded_es/prompt.gen.txt`. Show `experiments/grounded_es/data/bookings.csv`: `estado` has `Completado`, `Cancelado`, and `No presentado`. The shared glossary maps these to `Check-Out`, `Canceled`, and `No-Show`, and maps `id_huesped` to the passenger join. Same rows, same context, same scoring; this run writes to its own `travel_grounded_es` database. Score (~2 min). Expect the same three PASS lines as run 2. Refresh pgAdmin to show the tables in either grounded database and open `03_validate.sql` in the Query Tool as in rehearsal.
5. (7:30) Close: only the context changed between runs 1 and 2, and only the bookings export language between runs 2 and 3. Three separate databases keep the runs fully independent. The verdict is an executable check: exported CSV, refunds hash and independent read-only SQL on the actual database.
6. After the meetup, reset all three experiments (same commands as step 4 of the rehearsal) so the repository is ready for next time.

## Talking beats

- The data is real: 25 frozen rows from November 2016 arrivals (sampling seed 32), with synthetic identifiers, parties and refunds. Seven canceled bookings and one no-show bait the misread; excluding only the canceled status (run 3: `estado <> 'Cancelado'`) still admits the no-show. Knowing the words is not the same as knowing which status counts.
- "Passenger" vs "customer" is a join-key decision in any language: "pasajero" vs "cliente" in Spanish. Company 233 paid for 5 bookings and agency 9 arranged 6. Neither traveled. Guest g01 has 3 completed stays and $591 in room revenue.
- Run 1 vs run 2 isolates grounding; run 2 vs run 3 isolates the language crossing; run 1 vs run 3 shows the combined effect. Scoring is identical across all three runs.
- Each experiment gets its own PostgreSQL database (`travel_baseline`, `travel_grounded_en`, `travel_grounded_es`), created by `src/db/create_databases.py` under the single master user, so no run can see or overwrite another run's work, live in pgAdmin.
- Each grounding layer has its own job. The task-sized SKOS glossary is the lexical layer: it maps the words to columns, status values and join keys, in English and Spanish. The OKF docs are the operational layer: they carry the rules (which rows count, arrival month, revenue formula) and the data trust (lineage, quirks, freshness), with sources and review dates. The scorer is the executable check. "Why not just a glossary?" is what the demo answers. Production Snowflake, if mentioned, is a separate dialect and ingestion layer; the definitions and independent checks transfer.

## Fallback and shutdown

- Record all three runs before the meetup. Keep the recordings and a copy of the completed experiment files before resetting. To re-score live from that saved copy, run its ETL/SQL first to recreate the same database schema, then score. Run only one copy of this stack at a time (they share a Compose project name and default ports).
- `docker compose down` stops the stack and retains both named volumes. Use `docker compose down -v` only if you intentionally want to erase the PostgreSQL data and pgAdmin registrations. The credentials in `.env` apply when the volumes are first created, not as a way to change passwords on existing ones.
