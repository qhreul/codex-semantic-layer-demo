# baseline: no grounding

The ungrounded baseline. Codex gets the prompt, the raw CSVs and the schema sketch, nothing else: no glossary, no documentation, no working agreement. Runs 1 vs 2 isolate the effect of grounding.

- Prompt: generated from [data/prompt.template.txt](../../data/prompt.template.txt) into `experiments/baseline/output/prompt.gen.txt` (see Run below)
- Inputs: [data/csv/](../../data/csv/) (bookings.csv, parties.csv, refunds.csv) and the schema sketch [data/csv/schema.md](../../data/csv/schema.md)
- Database: `travel_baseline` (with the default `POSTGRES_DB_PREFIX=travel`)
- Expected outcome: typically FAIL on the snapshot check: a payer or agency named as top "passenger", or canceled/no-show rows counted as completed trips. An ungrounded guess can still be right; report the actual result. BLOCKED means there is no output to score.

## Setup (once)

Follow **Getting Started** in the [repository README](../../README.md): create `.env`, start the containers, install dependencies, create the three databases.

## Run

1. Open a VS Code window on the **repository root** (one window per experiment; all three can be open at once) and start a new Codex chat.
2. Generate the prompt from the repository root:

   ```powershell
   poetry run python -m src.demo.make_prompt baseline
   ```

   Paste the full text of the generated `experiments/baseline/output/prompt.gen.txt`, unchanged, into the chat. (The one-time `poetry run python -m src.demo.make_prompt --all` from **Getting Started** generates all three prompts at once.)
3. Codex writes everything it generates under `experiments/baseline/output/` (`output/sql/01_schema.sql`, `02_load.sql`, `03_validate.sql` and `output/etl.py`; the run adds `output/loyalty_snapshot.csv` and Codex adds `output/summary.md`). `output/` is gitignored, so generated files can never be committed; the committed inputs, fixtures and template stay outside it and pristine. Codex then runs:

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

Reset removes the demo schema in the database plus the whole `output/` folder in this experiment. Inputs, fixtures, the prompt template and the generated prompt are left intact.
