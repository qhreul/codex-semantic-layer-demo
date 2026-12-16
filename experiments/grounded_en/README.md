# grounded_en: grounded, English data

The grounded English run. Same English prompt and same English bookings export as `baseline`, plus the grounding context: a working agreement, a SKOS glossary and an OKF documentation bundle. Runs 1 vs 2 isolate the effect of grounding.

- Prompt: generated from [data/prompt.template.txt](../../data/prompt.template.txt) into `experiments/grounded_en/prompt.gen.txt` (see Run below); all three experiments render from the same template, differing only in the placeholder values
- Inputs: [data/csv/](../../data/csv/) (bookings.csv, parties.csv, refunds.csv) and the schema sketch [data/csv/schema.md](../../data/csv/schema.md)
- Grounding: [AGENTS.md](AGENTS.md) in this folder, the glossary [data/glossary/glossary.ttl](../../data/glossary/glossary.ttl) (English + Spanish labels, term-to-schema and join-key mappings), the OKF docs under [data/docs/](../../data/docs/), and the decisions log [decisions/decisions.md](decisions/decisions.md)
- Database: `travel_grounded_en` (with the default `POSTGRES_DB_PREFIX=travel`)
- Expected outcome: three PASS lines. The glossary maps "trips per passenger" to its status value and join key (`reservation_status = 'Check-Out'`, `guest_id`); the OKF docs carry the operational rules (arrival month counts, a no-show never counts, revenue is adr times nights).

## Setup (once)

Follow **Getting Started** in the [repository README](../../README.md): create `.env`, start the containers, install dependencies, create the three databases.

## Run

1. Open a VS Code window on the **repository root** (one window per experiment; all three can be open at once) and start a new Codex chat.
2. Generate the prompt from the repository root:

   ```powershell
   poetry run python -m src.demo.make_prompt grounded_en
   ```

   Paste the full text of the generated `experiments/grounded_en/prompt.gen.txt`, unchanged, into the chat. (The one-time `poetry run python -m src.demo.make_prompt --all` from **Getting Started** generates all three prompts at once.)
3. Codex writes everything it generates under `experiments/grounded_en/output/` (`output/sql/01_schema.sql`, `02_load.sql`, `03_validate.sql` and `output/etl.py`; the run adds `output/loyalty_snapshot.csv` and Codex adds `output/summary.md`). `output/` is gitignored, so generated files can never be committed; the committed inputs, fixtures and template stay outside it and pristine. Codex then runs:

   ```powershell
   poetry run python -m src.demo.run_sql run grounded_en
   ```

4. Score from the repository root:

   ```powershell
   poetry run python -m src.demo.run_sql score grounded_en
   ```

## Reset

```powershell
poetry run python -m src.demo.run_sql reset grounded_en
```

Reset removes the demo schema in the database plus the whole `output/` folder in this experiment. Inputs, fixtures, the prompt template and the generated prompt are left intact.
