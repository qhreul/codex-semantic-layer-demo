# Runbook: live demo, three runs (~9 minutes)

Windows, Codex chat in VS Code, PostgreSQL 17 and pgAdmin in Docker Desktop (Linux containers). Run the generated Python ETL and scorer on the host with Poetry, or use the container-only commands below. You don't need the Codex CLI. (The reference verification of the expected output ran on PostgreSQL 16.16; this repo targets PostgreSQL 17 by choice, and the demo SQL uses nothing version-specific.)

The demo is three runs over three VS Code windows, one per arm. Each arm has its own folder and its own PostgreSQL database, so all three windows are ready to run at once and no reset or prompt swap is needed between runs.

| Run | Window | Prompt | Bookings export | Context | Database | What it isolates |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `bare` | English | English | None | `travel_bare` | Baseline: no grounding |
| 2 | `grounded-en` | Same English | English | AGENTS.md + SKOS glossary + OKF docs | `travel_grounded_en` | Run 1 vs 2: grounding |
| 3 | `grounded-es` | Same English | Spanish headers and status codes | Same bilingual context as run 2 | `travel_grounded_es` | Run 2 vs 3: data language; run 1 vs 3: both |

Expected outcomes: run 1 typically names a payer or agency, or keeps canceled/no-show rows (an ungrounded guess can still be right; report the actual result). Runs 2 and 3 have the same expected English output: in run 2 the glossary maps the request to `reservation_status = 'Check-Out'` and the `guest_id` join; in run 3 it maps to `estado = 'Completado'` and the `id_huesped` join. `parties.csv` and `refunds.csv` are unchanged. Report the measured result, not a promised PASS.

## Before the meetup

1. Start Docker Desktop. Extract the package. In PowerShell at the package root, start the database and browser UI:

   ```powershell
   docker compose --env-file .env up -d --wait postgres pgadmin
   ```

   The first run downloads images; do it while online before the meetup. Both ports are localhost-only. If local port 5432 is taken, change `POSTGRES_PORT` in `.env` (for example to `55432`): Compose publishes that port and the Python runner reads the same `.env`, so nothing else changes. The pgAdmin connection always uses internal port `5432`. If port 5050 is taken, change only the host side of `127.0.0.1:5050:80` in `compose.yaml` and open that port in the browser.

2. For host ETL/scoring, install Python 3.12 or 3.13 and Poetry 2.2+ (2.x). In the repository root, install dependencies and create the three demo databases under the master user (safe to re-run; existing databases are left untouched):

   ```powershell
   poetry install
   poetry run python -m src.db.create_databases
   poetry run python src.demo.run_sql.py versions grounded-en
   ```

   **Container-only fallback:** instead of installing host Python or Poetry, run `docker compose --profile tooling build` from the root before the meetup, create the databases with `docker compose run --rm -T --entrypoint "poetry run python -m src.db.create_databases" grounded-en-tools`, then `docker compose run --rm -T grounded-en-tools versions`. On Linux, if your user isn't UID/GID 1000, first run `export TRAVEL_UID="$(id -u)" TRAVEL_GID="$(id -g)"` before using tooling services so you own the generated files.

3. **Set up pgAdmin.** Open [http://localhost:5050](http://localhost:5050) and sign in with the `PGADMIN_EMAIL` / `PGADMIN_PASSWORD` from `.env`. The first boot imports one entry, **Travel Demo**, registered with maintenance database `postgres`. Click it and supply the `POSTGRES_PASSWORD` from `.env` when asked (check **Save password** to skip this next time): the single master user sees all three demo databases under one server, which is what you show during the demo. If the entry is missing, right-click **Servers > Register > Server**. In **General**, set the name to `Travel Demo`. In **Connection**, enter host `postgres` (the Compose service name, not `localhost`: pgAdmin reaches the database over Compose's internal network), port `5432`, maintenance database `postgres`, and the master username and password from `.env`. If you changed `POSTGRES_USER` from the default `postgres`, also update `Username` in `pgadmin/servers.json`.

4. Confirm all three `prompt.txt` files contain the same English text. You can verify the Spanish headers and status labels with a dictionary by comparing them to the English pairs in `grounded-es/glossary/glossary.ttl`. You don't need Spanish fluency or a Spanish script. Rehearse once using the [reference solution](scoring/reference-solution/README.md). After running it, expand **Databases > travel_grounded_en > Schemas > demo > Tables** in pgAdmin. Refresh the schema or table node if it was open before the run. To demo the SQL, open **Query Tool** on `travel_grounded_en`, run `SET search_path TO demo;` in that tab, then open or paste `sql/03_validate.sql` and execute it. The top result should be `g01`, Ada Okafor, 3 stays, $591. Reset from the root after rehearsing:

   ```powershell
   poetry run python demo/run_sql.py reset bare
   poetry run python demo/run_sql.py reset grounded-en
   poetry run python demo/run_sql.py reset grounded-es
   ```

   For the container-only path, replace those three commands with `docker compose run --rm -T bare-tools reset`, `docker compose run --rm -T grounded-en-tools reset` and `docker compose run --rm -T grounded-es-tools reset`. Reset removes generated `sql/`, `etl.py`, `output/` and that arm's database schema only. It leaves inputs, fixtures, `prompt.txt` and pgAdmin registration intact.

5. Install/sign in to the Codex extension. Open **File > Open Folder** in three VS Code windows: one on `bare`, one on `grounded-en`, one on `grounded-es`. Open a new Codex chat and PowerShell terminal in each; use the same model and permissions. Keep the fixtures and the reference solution off screen and out of the agent's context.

## Live run

1. (0:00) Show the three-run table above. All three windows are already open, each with its own prompt, CSVs, schema sketch and database. The two grounded windows add `AGENTS.md`, the glossary, the OKF docs and a decisions log; the same grounding is used in both. Only the language of the bookings headers and status codes changes; the schema sketch matches each export.
2. (0:30) **Run 1, bare baseline.** In the **bare** window, paste the full `prompt.txt` into Codex chat. Let it write `etl.py` and the three SQL files, run them, then write the summary. If Codex requests permission, approve the supplied command or run it yourself from that arm: `poetry -C .. run python demo/run_sql.py run bare`. The database is already running. In container-only mode use `docker compose -f ../compose.yaml run --rm -T bare-tools run` instead and tell Codex you're using that path.
3. (2:00) Score from the **bare** terminal: `poetry -C .. run python demo/run_sql.py score bare` (container: `docker compose -f ../compose.yaml run --rm -T bare-tools score`). A payer/agency or incorrect completion filter should fail. An ungrounded guess can still be right; report the actual result. BLOCKED means there's no output to score.
4. (2:30) **Run 2, grounded English.** In the **grounded-en** window, paste the full English `prompt.txt`. The glossary maps "completed trips per passenger" to Check-Out bookings joined via `guest_id`. The manual run command here is `poetry -C .. run python demo/run_sql.py run grounded-en` (container: `docker compose -f ../compose.yaml run --rm -T grounded-en-tools run`).
5. (4:00) Score from the **grounded-en** terminal: `poetry -C .. run python demo/run_sql.py score grounded-en` (container: `docker compose -f ../compose.yaml run --rm -T grounded-en-tools score`). Expect three PASS lines.
6. (4:30) **Run 3, English request, Spanish data.** In the **grounded-es** window, paste the same English `prompt.txt`. Show `bookings.csv`: `estado` has `Completado`, `Cancelado`, and `No presentado`. The shared glossary maps these to `Check-Out`, `Canceled`, and `No-Show`, and maps `id_huesped` to the passenger join. Same rows, same context, same scoring; this run writes to its own `travel_grounded_es` database. The manual run command is `poetry -C .. run python demo/run_sql.py run grounded-es` (container: `docker compose -f ../compose.yaml run --rm -T grounded-es-tools run`).
7. (6:00) Score from the **grounded-es** terminal: `poetry -C .. run python demo/run_sql.py score grounded-es` (container: `docker compose -f ../compose.yaml run --rm -T grounded-es-tools score`). Expect the same three PASS lines as run 2. Refresh pgAdmin to show the tables in either grounded database and open `03_validate.sql` in the Query Tool as in rehearsal.
8. (7:30) Close: only the context changed between runs 1 and 2, and only the bookings export language between runs 2 and 3. Three separate databases keep the runs fully independent. The verdict is an executable check: exported CSV, refunds hash and independent read-only SQL on the actual database.
9. After the meetup, reset all three arms (same commands as step 4 of the rehearsal) so the package is ready for next time.

## Talking beats

- The data is real: 25 frozen rows from November 2016 arrivals (sampling seed 32), with synthetic identifiers, parties and refunds. Seven canceled bookings and one no-show bait the misread; Excluding only the canceled status (run 3: `estado <> 'Cancelado'`) still admits the no-show. Knowing the words is not the same as knowing which status counts.
- "Passenger" vs "customer" is a join-key decision in any language: "pasajero" vs "cliente" in Spanish. Company 233 paid for 5 bookings and agency 9 arranged 6. Neither traveled. Guest g01 has 3 completed stays and $591 in room revenue.
- Run 1 vs run 2 isolates grounding; run 2 vs run 3 isolates the language crossing; run 1 vs run 3 shows the combined effect. Scoring is identical across all three runs.
- Each arm gets its own PostgreSQL database (`travel_bare`, `travel_grounded_en`, `travel_grounded_es`), created by `src/db/create_databases.py` under the single master user, so no run can see or overwrite another run's work, live in pgAdmin.
- The task-sized SKOS glossary pins the local definitions in English and Spanish; the OKF docs say where they come from and when to revisit them. Production Snowflake, if mentioned, is a separate dialect and ingestion layer; the definitions and independent checks transfer.

## Fallback and shutdown

- Record all three runs before the meetup. Keep the recordings and a copy of the completed arm files before resetting. To re-score live from that saved copy, run its ETL/SQL first to recreate the same database schema, then score. Run only one copy of this stack at a time (they share a Compose project name and default ports).
- `docker compose down` stops the stack and retains both named volumes. Use `docker compose down -v` only if you intentionally want to erase the PostgreSQL data and pgAdmin registrations. The credentials in `.env` apply when the volumes are first created, not as a way to change passwords on existing ones.
