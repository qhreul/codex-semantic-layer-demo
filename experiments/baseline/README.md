# baseline: no grounding

The ungrounded baseline. Codex gets the prompt, the raw CSVs and the schema sketch, nothing else: no glossary, no documentation, no working agreement. Runs 1 vs 2 isolate the effect of grounding.

- Prompt: [data/prompt.txt](../../data/prompt.txt) (replace ARM with `baseline`)
- Inputs: [data/csv/](../../data/csv/) (bookings.csv, parties.csv, refunds.csv) and the schema sketch [data/csv/schema.md](../../data/csv/schema.md)
- Database: `travel_baseline` (with the default `POSTGRES_DB_PREFIX=travel`)
- Expected outcome: typically FAIL on the snapshot check: a payer or agency named as top "passenger", or canceled/no-show rows counted as completed trips. An ungrounded guess can still be right; report the actual result. BLOCKED means there is no output to score.

## Setup (once)

Follow **Getting Started** in the [repository README](../../README.md): create `.env`, start the containers, install dependencies, create the three databases.

## Run

1. Open a VS Code window on the **repository root** (one window per experiment; all three can be open at once) and start a new Codex chat.
2. Paste the full text of `data/prompt.txt`, replacing ARM with `baseline`.
3. Codex writes `experiments/baseline/sql/01_schema.sql`, `02_load.sql`, `03_validate.sql` and `experiments/baseline/etl.py`, then runs:

   ```powershell
   poetry run python -m src.demo.run_sql run baseline
   ```

4. Score from the repository root:

   ```powershell
   poetry run python -m src.demo.run_sql score baseline
   ```

## Reset

```powershell
poetry run python -m src.demo.run_sql reset baseline
```

Reset removes the demo schema in the database plus `sql/`, `etl.py` and `output/` in this folder. Inputs, fixtures and the prompt are left intact.
