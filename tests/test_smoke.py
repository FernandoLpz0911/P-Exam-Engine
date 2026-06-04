"""Phase 0 smoke tests — verify the scaffold and health endpoint are working."""

import importlib

import pytest
from fastapi.testclient import TestClient

from engine.main import app

client = TestClient(app)


def test_health_returns_200():
    response = client.get("/health")
    assert response.status_code == 200


def test_health_has_cuda_and_db_fields():
    data = client.get("/health").json()
    assert "cuda" in data
    assert "db" in data


def test_health_fields_are_booleans():
    data = client.get("/health").json()
    assert isinstance(data["cuda"], bool)
    assert isinstance(data["db"], bool)


def test_health_db_is_reachable():
    data = client.get("/health").json()
    assert data["db"] is True


def test_scipy_imports():
    binom = importlib.import_module("scipy.stats").binom
    norm = importlib.import_module("scipy.stats").norm
    assert abs(binom.pmf(2, 5, 0.4) - 0.3456) < 1e-4
    assert abs(norm.cdf(0.0) - 0.5) < 1e-6


def test_engine_subpackages_importable():
    for module in [
        "engine.db",
        "engine.scheduler",
        "engine.tracing",
        "engine.generation",
        "engine.feedback",
        "engine.analytics",
    ]:
        importlib.import_module(module)
