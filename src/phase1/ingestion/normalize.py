from __future__ import annotations

import re
import unicodedata
from typing import Any

from .models import Restaurant


MISSING_STRINGS = {"", "na", "n/a", "none", "null", "-", "--", "new", "nan"}


def _clean_text(value: Any) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", text)
    return re.sub(r"\s+", " ", text)


def _norm_key(value: str) -> str:
    return _clean_text(value).casefold()


def _first_present(row: dict[str, Any], keys: list[str]) -> Any:
    for key in keys:
        if key in row and row[key] not in (None, ""):
            return row[key]
    return None


def parse_rating(value: Any) -> float | None:
    text = _clean_text(value)
    if not text:
        return None
    if text.casefold() in MISSING_STRINGS:
        return None
    match = re.search(r"\d+(\.\d+)?", text)
    if not match:
        return None
    parsed = float(match.group(0))
    if 0 <= parsed <= 5:
        return parsed
    return None


def parse_estimated_cost(value: Any) -> float | None:
    text = _clean_text(value)
    if not text:
        return None
    if text.casefold() in MISSING_STRINGS:
        return None

    normalized = text.replace(",", "")
    numbers = re.findall(r"\d+(?:\.\d+)?", normalized)
    if not numbers:
        return None
    return float(numbers[0])


def derive_cost_band(estimated_cost: float | None) -> str:
    if estimated_cost is None:
        return "unknown"
    if estimated_cost <= 600:
        return "low"
    if estimated_cost <= 1500:
        return "medium"
    return "high"


def parse_cuisines(value: Any) -> list[str]:
    text = _clean_text(value)
    if not text:
        return []
    chunks = [part.strip() for part in re.split(r"[,/|]", text)]
    output: list[str] = []
    seen: set[str] = set()
    for chunk in chunks:
        if not chunk:
            continue
        key = _norm_key(chunk)
        if key in seen:
            continue
        seen.add(key)
        output.append(chunk)
    return output


def parse_location(value: Any) -> str:
    return _clean_text(value)


def parse_name(value: Any) -> str:
    return _clean_text(value)


def dedupe_key(name: str, location: str) -> str:
    return f"{_norm_key(name)}::{_norm_key(location)}"


def normalize_row(row: dict[str, Any], row_index: int) -> Restaurant | None:
    name = parse_name(
        _first_present(row, ["name", "restaurant_name", "Restaurant Name", "title"])
    )
    location = parse_location(
        _first_present(row, ["location", "city", "locality", "Location"])
    )
    if not name or not location:
        return None

    cuisines = parse_cuisines(_first_present(row, ["cuisines", "cuisine", "Cuisine"]))
    rating = parse_rating(_first_present(row, ["rating", "aggregate_rating", "Rating"]))
    estimated_cost = parse_estimated_cost(
        _first_present(
            row,
            [
                "estimated_cost",
                "average_cost_for_two",
                "cost_for_two",
                "Average Cost for two",
            ],
        )
    )
    cost_band = derive_cost_band(estimated_cost)

    raw_metadata = {
        "raw_rating": _first_present(row, ["rating", "aggregate_rating", "Rating"]),
        "raw_cost": _first_present(
            row,
            [
                "estimated_cost",
                "average_cost_for_two",
                "cost_for_two",
                "Average Cost for two",
            ],
        ),
    }

    return Restaurant(
        restaurant_id=f"row-{row_index}",
        name=name,
        location=location,
        cuisines=cuisines,
        estimated_cost=estimated_cost,
        cost_band=cost_band,
        rating=rating,
        raw_metadata=raw_metadata,
    )
