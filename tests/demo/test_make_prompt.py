import pytest

from src.demo import make_prompt
from src.db.postgres_connector import ARMS


def test_render_fills_every_placeholder_for_all_experiments():
    for arm in ARMS:
        rendered = make_prompt.render(arm)
        assert "{{" not in rendered
        assert f"experiments/{arm}/" in rendered
        assert f"travel_{arm} database" in rendered


def test_render_uses_shared_data_for_baseline_and_grounded_en():
    for arm in ("baseline", "grounded_en"):
        rendered = make_prompt.render(arm)
        assert "is data/csv/, with its schema sketch at data/csv/schema.md" in rendered
        assert make_prompt.ENGLISH_NOTE in rendered


def test_render_uses_own_data_and_spanish_note_for_grounded_es():
    rendered = make_prompt.render("grounded_es")
    assert (
        "is experiments/grounded_es/data/, with its schema sketch at "
        "experiments/grounded_es/data/schema.md" in rendered
    )
    assert make_prompt.SPANISH_NOTE in rendered


def test_render_reads_database_prefix_from_environment(monkeypatch):
    monkeypatch.setenv("POSTGRES_DB_PREFIX", "demo")
    assert "demo_baseline database" in make_prompt.render("baseline")


def test_render_rejects_unknown_placeholder():
    with pytest.raises(ValueError, match="Unknown placeholder"):
        make_prompt.render("baseline", "Hello {{NO_SUCH_THING}}.")


def test_render_rejects_unfilled_placeholder(monkeypatch):
    values = make_prompt.variables("baseline")
    values["ARM"] = "still {{DATABASE}}"
    monkeypatch.setattr(make_prompt, "variables", lambda arm: values)
    with pytest.raises(ValueError, match="Unfilled placeholder"):
        make_prompt.render("baseline", "{{ARM}}. {{ARM}}")


def test_render_rejects_unknown_experiment():
    with pytest.raises(ValueError, match="Unknown demo experiment"):
        make_prompt.render("grounded_fr")


def test_render_places_all_generated_files_under_output():
    for arm in ARMS:
        rendered = make_prompt.render(arm)
        assert f"experiments/{arm}/output/sql/01_schema.sql" in rendered
        assert f"experiments/{arm}/output/sql/02_load.sql" in rendered
        assert f"experiments/{arm}/output/sql/03_validate.sql" in rendered
        assert f"experiments/{arm}/output/etl.py" in rendered
        assert f"experiments/{arm}/output/loyalty_snapshot.csv" in rendered
        assert f"experiments/{arm}/output/summary.md" in rendered


def test_check_passes_on_the_committed_template(capsys):
    assert make_prompt.check() == 0
    assert "Prompt check passed" in capsys.readouterr().out


def test_check_flags_stale_generated_file(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(make_prompt, "EXPERIMENTS", tmp_path)
    for arm in ARMS:
        (tmp_path / arm / "output").mkdir(parents=True)
    (tmp_path / "baseline" / "output" / make_prompt.GENERATED_NAME).write_text(
        "stale prompt", encoding="utf-8"
    )
    assert make_prompt.check() == 1
    assert "stale" in capsys.readouterr().err


def test_write_creates_the_generated_prompt(tmp_path, monkeypatch):
    monkeypatch.setattr(make_prompt, "EXPERIMENTS", tmp_path)
    path = make_prompt.write("grounded_en")
    assert path == tmp_path / "grounded_en" / "output" / make_prompt.GENERATED_NAME
    assert path.read_text(encoding="utf-8") == make_prompt.render("grounded_en")
