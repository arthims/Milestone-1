from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Iterable

from .models import IngestionStats, Restaurant
from .normalize import dedupe_key, normalize_row


def _load_from_huggingface(dataset_name: str, split: str) -> list[dict[str, Any]]:
    try:
        from datasets import load_dataset  # type: ignore
    except ImportError as exc:  # pragma: no cover - dependency may be absent locally
        raise RuntimeError(
            "datasets package is required for Hugging Face loading. "
            "Install with: pip install datasets"
        ) from exc

    dataset = load_dataset(dataset_name, split=split)
    return [dict(row) for row in dataset]


def _load_from_local(path: Path) -> list[dict[str, Any]]:
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return [dict(item) for item in data]
        raise ValueError("JSON source must be a list of objects.")

    if path.suffix.lower() == ".csv":
        with path.open("r", newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            return [dict(row) for row in reader]

    raise ValueError("Unsupported local source format. Use .json or .csv")


def _load_raw_rows(
    *,
    source: str = "huggingface",
    dataset_name: str = "ManikaSaini/zomato-restaurant-recommendation",
    split: str = "train",
    local_path: str | None = None,
) -> list[dict[str, Any]]:
    if source == "huggingface":
        return _load_from_huggingface(dataset_name=dataset_name, split=split)
    if source == "local":
        if not local_path:
            raise ValueError("local_path is required when source='local'.")
        return _load_from_local(Path(local_path))
    raise ValueError("Invalid source. Expected 'huggingface' or 'local'.")


def iter_restaurants(
    *,
    source: str = "huggingface",
    dataset_name: str = "ManikaSaini/zomato-restaurant-recommendation",
    split: str = "train",
    local_path: str | None = None,
) -> Iterable[Restaurant]:
    rows = _load_raw_rows(
        source=source,
        dataset_name=dataset_name,
        split=split,
        local_path=local_path,
    )

    seen_keys: set[str] = set()
    for row_index, row in enumerate(rows):
        normalized = normalize_row(row, row_index=row_index)
        if normalized is None:
            continue
        key = dedupe_key(normalized.name, normalized.location)
        if key in seen_keys:
            continue
        seen_keys.add(key)
        yield normalized


def load_restaurants(
    *,
    source: str = "huggingface",
    dataset_name: str = "ManikaSaini/zomato-restaurant-recommendation",
    split: str = "train",
    local_path: str | None = None,
) -> tuple[list[Restaurant], IngestionStats]:
    rows = _load_raw_rows(
        source=source,
        dataset_name=dataset_name,
        split=split,
        local_path=local_path,
    )
    stats = IngestionStats(total_rows=len(rows))

    output: list[Restaurant] = []
    seen_keys: set[str] = set()
    for row_index, row in enumerate(rows):
        normalized = normalize_row(row, row_index=row_index)
        if normalized is None:
            stats.dropped_rows += 1
            continue
        key = dedupe_key(normalized.name, normalized.location)
        if key in seen_keys:
            stats.duplicate_rows += 1
            continue
        seen_keys.add(key)
        output.append(normalized)
        stats.valid_rows += 1

    return output, stats
