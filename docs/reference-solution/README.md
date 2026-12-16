# Reference solution (not part of any experiment)

With PostgreSQL and pgAdmin started from the repository root, copy known-good SQL and ETL into a fresh or reset `grounded_en` experiment. These copy commands overwrite files of the same name; use them for rehearsal, not a live Codex run.

PowerShell:

```powershell
New-Item -ItemType Directory -Force experiments/grounded_en/output/sql | Out-Null
Copy-Item docs/reference-solution/*.sql experiments/grounded_en/output/sql/
Copy-Item docs/reference-solution/etl.py experiments/grounded_en/output/
poetry run python -m src.demo.run_sql run grounded_en
poetry run python -m src.demo.run_sql score grounded_en
```

On macOS/Linux, use `mkdir -p experiments/grounded_en/output/sql && cp docs/reference-solution/*.sql experiments/grounded_en/output/sql/ && cp docs/reference-solution/etl.py experiments/grounded_en/output/`; Poetry commands are identical.

**Container-only:** after `docker compose --profile tooling build`, replace the two Poetry commands with `docker compose run --rm -T grounded_en-tools run` and `docker compose run --rm -T grounded_en-tools score`.

The runner rebuilds the `demo` schema, executes `01_schema.sql`, calls `etl.py` to import both CSVs, runs `02_load.sql`, and exports the result of `03_validate.sql`. The reference ETL streams data over the connection using `COPY FROM STDIN`, so the database container doesn't need the CSVs mounted. Score should show three PASS lines. The top row is `g01,Ada Okafor,3,591.00`. In the live task, Codex also writes `output/summary.md`.

Reset the experiment using `poetry run python -m src.demo.run_sql reset grounded_en` (or `docker compose run --rm -T grounded_en-tools reset`) before the live run.
