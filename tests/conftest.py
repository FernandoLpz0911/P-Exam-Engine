from pathlib import Path

import pytest

from engine.db.seed import load as seed_load

SEED_PATH = Path("data/concept_graph.seed.json")


@pytest.fixture
def seeded_db(tmp_path, monkeypatch):
    """Fixture: isolated SQLite DB seeded with the full concept graph."""
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    seed_load(SEED_PATH)
    yield
