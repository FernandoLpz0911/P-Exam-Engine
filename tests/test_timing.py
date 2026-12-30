from fastapi.testclient import TestClient

from engine.config import SECONDS_PER_QUESTION
from engine.db import dao
from engine.main import app


def test_share_of_answers_slower_than_the_exam_pace(seeded_db):
    session_id, _ = dao.create_session()
    concept_id = dao.get_all_concepts()[0].id
    limit_ms = SECONDS_PER_QUESTION * 1000
    for elapsed_ms in (limit_ms - 1000, limit_ms, limit_ms + 1000, limit_ms + 2000):
        item_id = dao.log_shown(
            session_id=session_id,
            concept_id=concept_id,
            problem_kind="k",
            params_json="{}",
            correct_answer="1",
        )
        dao.log_answered(
            item_id=item_id, user_answer="1", is_correct=True, grade=3, elapsed_ms=elapsed_ms
        )
    rows = TestClient(app).get("/analytics/timing").json()
    row = next(r for r in rows if r["concept_id"] == concept_id)
    assert row["n_answered"] == 4
    assert row["pct_over_target"] == 50.0
