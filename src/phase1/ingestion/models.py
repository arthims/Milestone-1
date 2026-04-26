from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


CostBand = str  # low | medium | high | unknown


@dataclass(slots=True)
class Restaurant:
    restaurant_id: str
    name: str
    location: str
    cuisines: list[str]
    estimated_cost: float | None
    cost_band: CostBand
    rating: float | None
    raw_metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class IngestionStats:
    total_rows: int = 0
    valid_rows: int = 0
    dropped_rows: int = 0
    duplicate_rows: int = 0
