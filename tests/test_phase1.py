"""Phase 1 tests — concept graph data layer."""

import pytest
from fastapi.testclient import TestClient

from engine.db import dao
from engine.db.seed import _validate
from engine.main import app

client = TestClient(app)


def test_validate_rejects_dangling_prereq():
    nodes = [
        {
            "id": "a", "name": "A", "category": "general",
            "exam_weight_tier": 1, "prerequisites": ["missing"], "generator": None,
        }
    ]
    with pytest.raises(ValueError, match="dangling prerequisite"):
        _validate(nodes)


def test_validate_rejects_direct_cycle():
    nodes = [
        {
            "id": "a", "name": "A", "category": "general",
            "exam_weight_tier": 1, "prerequisites": ["b"], "generator": None,
        },
        {
            "id": "b", "name": "B", "category": "general",
            "exam_weight_tier": 1, "prerequisites": ["a"], "generator": None,
        },
    ]
    with pytest.raises(ValueError, match="[Cc]ycle"):
        _validate(nodes)


def test_validate_rejects_indirect_cycle():
    nodes = [
        {
            "id": "a", "name": "A", "category": "general",
            "exam_weight_tier": 1, "prerequisites": ["c"], "generator": None,
        },
        {
            "id": "b", "name": "B", "category": "general",
            "exam_weight_tier": 1, "prerequisites": ["a"], "generator": None,
        },
        {
            "id": "c", "name": "C", "category": "general",
            "exam_weight_tier": 1, "prerequisites": ["b"], "generator": None,
        },
    ]
    with pytest.raises(ValueError, match="[Cc]ycle"):
        _validate(nodes)


def test_validate_accepts_valid_dag():
    nodes = [
        {
            "id": "a", "name": "A", "category": "general",
            "exam_weight_tier": 1, "prerequisites": [], "generator": None,
        },
        {
            "id": "b", "name": "B", "category": "general",
            "exam_weight_tier": 1, "prerequisites": ["a"], "generator": None,
        },
        {
            "id": "c", "name": "C", "category": "general",
            "exam_weight_tier": 1, "prerequisites": ["a", "b"], "generator": None,
        },
    ]
    _validate(nodes)  # should not raise


def test_seed_loads_44_concepts(seeded_db):
    assert len(dao.get_all_concepts()) == 44


def test_all_prereqs_reference_existing_concepts(seeded_db):
    concepts = dao.get_all_concepts()
    all_ids = {c.id for c in concepts}
    for concept in concepts:
        for prereq_id in concept.prerequisites:
            assert prereq_id in all_ids, f"'{concept.id}' → dangling prereq '{prereq_id}'"


def test_concept_fields_populated(seeded_db):
    concept = dao.get_concept("uv.binomial")
    assert concept is not None
    assert concept.name == "Binomial distribution"
    assert concept.category == "univariate"
    assert concept.exam_weight_tier == 2
    assert "gp.combinatorics" in concept.prerequisites
    assert concept.generator is not None


def test_concepts_endpoint_returns_200(seeded_db):
    assert client.get("/concepts").status_code == 200


def test_concepts_endpoint_returns_44_nodes(seeded_db):
    data = client.get("/concepts").json()
    assert len(data["nodes"]) == 44


def test_concepts_endpoint_edges_consistent(seeded_db):
    data = client.get("/concepts").json()
    node_ids = {n["id"] for n in data["nodes"]}
    for edge in data["edges"]:
        assert edge["concept_id"] in node_ids
        assert edge["prereq_id"] in node_ids


def test_concept_index_generated(seeded_db):
    from engine.tracing.concept_index import load
    index = load()
    assert len(index) == 44
    assert len(set(index.values())) == 44  # all indices unique
    assert all(isinstance(v, int) for v in index.values())
