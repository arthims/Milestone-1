# Dataset Contract (Draft, v1)

Source dataset:
[ManikaSaini/zomato-restaurant-recommendation](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation)

This contract defines how raw dataset columns map to internal fields used by the application.

## Internal Canonical Fields

- `restaurant_id` (string)
- `name` (string)
- `location` (string)
- `cuisines` (string array)
- `estimated_cost` (number | null)
- `cost_band` (`low` | `medium` | `high` | `unknown`)
- `rating` (number | null)
- `raw_metadata` (object, optional for debugging)

## Mapping Guidelines

- Raw restaurant name -> `name`
- Raw city/locality/location -> `location`
- Raw cuisine text -> `cuisines` (split and trimmed list)
- Raw cost for two / average cost -> `estimated_cost`
- Raw rating -> `rating`

## Normalization Rules (Planned)

- Trim whitespace and normalize casing for matching
- Parse rating into numeric `0-5` or set `null` when invalid
- Convert cost strings into a numeric value where possible
- Derive `cost_band` using configurable thresholds
- Preserve unmapped source fields in `raw_metadata` if needed

## Missing Data Policy (Planned)

- Missing `name` or `location`: record is excluded
- Missing `rating` or `estimated_cost`: record is kept with `null`
- Empty cuisines: set `cuisines=[]` and reduce candidate priority

## Validation Checks (Planned)

- Reject rows with impossible ratings (less than 0 or greater than 5 after parse)
- Detect duplicate restaurants using normalized `(name, location)` keys
- Track ingestion summary metrics:
  - total rows
  - valid rows
  - dropped rows
  - duplicate rows
