from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def examples_dir() -> Path:
    return EXAMPLES


def load_json(relative: str) -> dict:
    path = EXAMPLES / relative
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def load_text(relative: str) -> str:
    return (EXAMPLES / relative).read_text(encoding="utf-8")
