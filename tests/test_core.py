import json
from pathlib import Path

import pytest

from codex.core import Codex, Entry


@pytest.fixture
def sample_entries() -> list[dict]:
    return [
        {
            "id": "b",
            "title": "Beta",
            "category": "Concepts",
            "summary": "Second entry",
            "content": "Detailed text",
            "tags": ["blue"],
        },
        {
            "id": "a",
            "title": "Alpha",
            "category": "Guides",
            "summary": "First entry",
            "content": "More details",
            "tags": ["green", "start"],
        },
    ]


def write_entries(tmp_path: Path, entries: list[dict]) -> Path:
    data_path = tmp_path / "codex.json"
    data_path.write_text(json.dumps(entries), encoding="utf-8")
    return data_path


def test_entry_round_trip() -> None:
    payload = {
        "id": "alpha",
        "title": "Alpha",
        "category": "Guides",
        "summary": "Short summary",
        "content": "Body text",
        "tags": ["one", "two"],
    }
    entry = Entry.from_dict(payload)
    assert entry.to_dict() == payload


def test_codex_sorting(tmp_path: Path, sample_entries: list[dict]) -> None:
    codex = Codex(write_entries(tmp_path, sample_entries))
    titles = [entry.title for entry in codex.list_entries()]
    assert titles == ["Alpha", "Beta"]


@pytest.mark.parametrize(
    "query,category,expected_ids",
    [
        ("alpha", None, ["a"]),
        ("details", None, ["a"]),
        ("blue", None, ["b"]),
        (None, "Concepts", ["b"]),
        ("entry", "Guides", ["a"]),
    ],
)
def test_search_filters(tmp_path: Path, sample_entries: list[dict], query, category, expected_ids):
    codex = Codex(write_entries(tmp_path, sample_entries))
    results = codex.search(query, category=category)
    assert [entry.identifier for entry in results] == expected_ids
