"""Data ingestion package for phase 1."""

from .loader import iter_restaurants, load_restaurants
from .models import IngestionStats, Restaurant

__all__ = [
    "Restaurant",
    "IngestionStats",
    "iter_restaurants",
    "load_restaurants",
]
