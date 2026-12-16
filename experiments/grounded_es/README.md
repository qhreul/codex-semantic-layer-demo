# grounded_es: grounded, Spanish data

English request, Spanish data. The same English prompt and the same grounding context as `grounded_en`, but the bookings export has Spanish headers and status codes (`estado`: Completado, Cancelado, No presentado). Runs 2 vs 3 isolate the data language; runs 1 vs 3 show the combined effect.

- Prompt: generated from [data/prompt.template.txt](../../data/prompt.template.txt) into `experiments/grounded_es/output/prompt.gen.txt` (see Run below); all three experiments render from the same template, differing only in the placeholder values
- Inputs: [data/](data/) in this folder (Spanish bookings.csv; parties.csv and refunds.csv are unchanged) and the schema sketch [data/schema.md](data/schema.md)
- Grounding: [AGENTS.md](AGENTS.md) in this folder, the shared bilingual glossary [data/glossary/glossary.ttl](../../data/glossary/glossary.ttl) (maps `Completado` to `Check-Out` and `id_huesped` to the passenger join), the OKF docs under [data/docs/](../../data/docs/), and the decisions log [decisions/decisions.md](decisions/decisions.md)
- Database: `travel_grounded_es` (with the default `POSTGRES_DB_PREFIX=travel`)
- Expected outcome: the same three PASS lines and the same expected English output as `grounded_en` (top row: `g01`, Ada Okafor, 3 stays, $591.00). No Spanish fluency is needed: the glossary pairs every localized header and status with its English source term.

## Provenance

The 25 rows are a frozen subset of the public Hotel Booking Demand dataset (November 2016 arrivals); see **Provenance** in the [repository README](../../README.md) and [docs/SELECTION.md](../../docs/SELECTION.md) for the full selection record.

## Setup (once)

Follow **Getting Started** in the [repository README](../../README.md): create `.env`, start the containers, install dependencies, create the three databases.

## Run

1. Open a VS Code window on the **repository root** (one window per experiment; all three can be open at once) and start a new Codex chat.
2. Generate the prompt from the repository root:

   ```powershell
   poetry run python -m src.demo.make_prompt grounded_es
   ```

   Paste the full text of the generated `experiments/grounded_es/output/prompt.gen.txt`, unchanged, into the chat. (The one-time `poetry run python -m src.demo.make_prompt --all` from **Getting Started** generates all three prompts at once.)
3. Codex writes everything it generates under `experiments/grounded_es/output/` (`output/sql/01_schema.sql`, `02_load.sql`, `03_validate.sql` and `output/etl.py`; the run adds `output/loyalty_snapshot.csv` and Codex adds `output/summary.md`). `output/` is gitignored, so generated files can never be committed; the committed inputs, fixtures and template stay outside it and pristine. Codex then runs:

   ```powershell
   poetry run python -m src.demo.run_sql run grounded_es
   ```

4. Score from the repository root:

   ```powershell
   poetry run python -m src.demo.run_sql score grounded_es
   ```

## Reset

```powershell
poetry run python -m src.demo.run_sql reset grounded_es
```

Reset removes the demo schema in the database plus the whole `output/` folder in this experiment. Inputs, fixtures, the prompt template and the generated prompt are left intact.
