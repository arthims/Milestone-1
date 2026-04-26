from __future__ import annotations

import json
from pathlib import Path

from src.phase1.ingestion import load_restaurants
from src.phase1.ingestion.normalize import (
    derive_cost_band,
    parse_cuisines,
    parse_estimated_cost,
    parse_rating,
)


def test_parse_rating_formats() -> None:
    assert parse_rating("4.2/5") == 4.2
    assert parse_rating("NEW") is None
    assert parse_rating("") is None
    assert parse_rating(3.9) == 3.9
    assert parse_rating("7.0") is None


def test_parse_cost_and_band() -> None:
    assert parse_estimated_cost("INR 500 for two") == 500.0
    assert parse_estimated_cost("1,200") == 1200.0
    assert parse_estimated_cost("N/A") is None
    assert derive_cost_band(500) == "low"
    assert derive_cost_band(1200) == "medium"
    assert derive_cost_band(2200) == "high"
    assert derive_cost_band(None) == "unknown"


def test_parse_cuisines_dedupes() -> None:
    assert parse_cuisines("Italian, Chinese, italian") == ["Italian", "Chinese"]
    assert parse_cuisines("") == []


def test_load_restaurants_local_json(tmp_path: Path) -> None:
    sample = [
        {
            "name": "Cafe Blue",
            "location": "Bangalore",
            "cuisines": "Italian, Chinese",
            "rating": "4.2/5",
            "average_cost_for_two": "800",
        },
        {
            "name": "Cafe Blue",
            "location": " Bangalore ",
            "cuisines": "Italian",
            "rating": "4.1",
            "average_cost_for_two": "900",
        },
        {
            "name": "",
            "location": "Delhi",
            "rating": "3.9",
        },
    ]
    sample_path = tmp_path / "restaurants.json"
    sample_path.write_text(json.dumps(sample), encoding="utf-8")

    rows, stats = load_restaurants(source="local", local_path=str(sample_path))

    assert len(rows) == 1
    assert rows[0].name == "Cafe Blue"
    assert rows[0].location == "Bangalore"
    assert rows[0].cost_band == "medium"
    assert stats.total_rows == 3
    assert stats.valid_rows == 1
    assert stats.duplicate_rows == 1
    assert stats.dropped_rows == 1
