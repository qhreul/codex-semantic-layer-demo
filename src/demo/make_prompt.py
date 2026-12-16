"""Render the canonical prompt template into one prompt per demo experiment.

data/prompt.template.txt is the single source of truth for the demo prompt.
This module renders it once per experiment into
experiments/<arm>/output/prompt.gen.txt
(gitignored), filling the per-experiment placeholders:

- {{ARM}}: the experiment name (baseline, grounded_en, grounded_es)
- {{DATA_DIR}} / {{SCHEMA_SKETCH}}: where that experiment's bookings export lives
- {{DATABASE}}: that experiment's PostgreSQL database (from POSTGRES_DB_PREFIX)
- {{LANGUAGE_NOTE}}: one sentence on the language of the bookings export

"Same prompt, different grounding" is the point of the demo, so --check
renders all three prompts and fails if they differ in anything beyond the
placeholder values.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.db.postgres_connector import ARMS, database_name

TEMPLATE = ROOT / "data" / "prompt.template.txt"
EXPERIMENTS = ROOT / "experiments"
GENERATED_NAME = "prompt.gen.txt"

PLACEHOLDER = re.compile(r"\{\{\s*([A-Z_]+)\s*\}\}")

ENGLISH_NOTE = "The export uses English headers and status codes."
SPANISH_NOTE = "The export uses Spanish headers and status codes."


def variables(arm):
    """Return the placeholder values for one demo experiment."""
    if arm not in ARMS:
        raise ValueError(f"Unknown demo experiment: {arm}")
    if arm == "grounded_es":
        data_dir = "experiments/grounded_es/data/"
        schema_sketch = "experiments/grounded_es/data/schema.md"
        language_note = SPANISH_NOTE
    else:
        data_dir = "data/csv/"
        schema_sketch = "data/csv/schema.md"
        language_note = ENGLISH_NOTE
    return {
        "ARM": arm,
        "DATA_DIR": data_dir,
        "SCHEMA_SKETCH": schema_sketch,
        "DATABASE": database_name(arm),
        "LANGUAGE_NOTE": language_note,
    }


def render(arm, template_text=None):
    """Render the template for one demo experiment.

    Raises ValueError on an unknown placeholder in the template or on a
    placeholder left unfilled.
    """
    if template_text is None:
        template_text = TEMPLATE.read_text(encoding="utf-8")
    values = variables(arm)
    unknown = set(PLACEHOLDER.findall(template_text)) - set(values)
    if unknown:
        raise ValueError(
            "Unknown placeholder(s) in data/prompt.template.txt: "
            + ", ".join(sorted(unknown))
        )

    def fill(match):
        return values[match.group(1)]

    rendered = PLACEHOLDER.sub(fill, template_text)
    leftover = PLACEHOLDER.findall(rendered)
    if leftover:
        raise ValueError(
            "Unfilled placeholder(s) after rendering: " + ", ".join(sorted(leftover))
        )
    return rendered


def generated_path(arm):
    """Return the path of the generated prompt for one demo experiment."""
    return EXPERIMENTS / arm / "output" / GENERATED_NAME


def _display(path):
    try:
        return path.relative_to(ROOT)
    except ValueError:
        return path


def write(arm):
    """Render one experiment's prompt and write its prompt.gen.txt."""
    path = generated_path(arm)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render(arm), encoding="utf-8")
    print(f"Wrote {_display(path)}.")
    return path


def normalize(rendered, arm):
    """Replace an experiment's placeholder values back with their tokens.

    Values are replaced longest first so that values containing the arm name
    (the grounded_es data path, the database names) are matched before the
    bare arm name.
    """
    for key, value in sorted(
        variables(arm).items(), key=lambda item: len(item[1]), reverse=True
    ):
        rendered = rendered.replace(value, "{{" + key + "}}")
    return rendered


def check():
    """Fail if the three rendered prompts differ beyond the placeholder values.

    Also fails if a prompt.gen.txt on disk is stale relative to the template.
    """
    problems = []
    normalized = {}
    for arm in ARMS:
        try:
            normalized[arm] = normalize(render(arm), arm)
        except ValueError as exc:
            problems.append(f"{arm}: {exc}")
    if len(normalized) == len(ARMS):
        reference = normalized[ARMS[0]]
        for arm in ARMS[1:]:
            if normalized[arm] != reference:
                problems.append(
                    f"{arm}: rendered prompt differs from {ARMS[0]} beyond the "
                    "placeholder values; edit data/prompt.template.txt so all "
                    "experiments share one canonical prompt."
                )
    for arm in ARMS:
        path = generated_path(arm)
        if path.is_file() and path.read_text(encoding="utf-8") != render(arm):
            problems.append(
                f"{arm}: {_display(path)} is stale; regenerate with "
                f"python -m src.demo.make_prompt {arm} (or --all)."
            )
    if problems:
        for problem in problems:
            print(f"prompt check failed: {problem}", file=sys.stderr)
        return 1
    print(
        "Prompt check passed: all three experiments render the same prompt "
        "apart from the placeholder values, and generated files are fresh."
    )
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("arm", nargs="?", choices=ARMS)
    group.add_argument(
        "--all",
        action="store_true",
        help="render every experiment's prompt.gen.txt",
    )
    group.add_argument(
        "--check",
        action="store_true",
        help="verify the rendered prompts are identical apart from the "
        "placeholder values, and that generated files are fresh",
    )
    args = parser.parse_args()
    try:
        if args.check:
            return check()
        arms = ARMS if args.all else (args.arm,)
        if arms == (None,):
            parser.error("supply a demo experiment, --all or --check")
        for arm in arms:
            write(arm)
        return 0
    except (OSError, ValueError) as exc:
        print(f"make_prompt could not finish: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
