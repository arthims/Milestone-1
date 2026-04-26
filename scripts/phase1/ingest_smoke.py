from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.phase1.ingestion import load_restaurants  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Phase 1 ingestion smoke test")
    parser.add_argument("--source", choices=["huggingface", "local"], default="local")
    parser.add_argument("--local-path", default="", help="Local .json or .csv file path")
    parser.add_argument("--limit", type=int, default=3)
    args = parser.parse_args()

    kwargs = {"source": args.source}
    if args.source == "local":
        if not args.local_path:
            parser.error("--local-path is required when --source local")
        kwargs["local_path"] = args.local_path

    restaurants, stats = load_restaurants(**kwargs)
    print(
        json.dumps(
            {
                "stats": {
                    "total_rows": stats.total_rows,
                    "valid_rows": stats.valid_rows,
                    "dropped_rows": stats.dropped_rows,
                    "duplicate_rows": stats.duplicate_rows,
                },
                "preview": [asdict(r) for r in restaurants[: args.limit]],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
