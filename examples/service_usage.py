# examples/service_usage.py
"""
Example of using csv-ai-mapper as a library inside another service.

Think of this as what a microservice might do:
- Receive a CSV file path and a schema path
- Call the mapping logic
- Return a mapped DataFrame or write to a location
"""

import json
from pathlib import Path

from csv_ai_mapper.repair import read_csv_with_placeholders
from csv_ai_mapper.schema import load_schema
from csv_ai_mapper.embeddings import Embedder
from csv_ai_mapper.mapping import compute_mapping, apply_mapping_locally


def map_csv_to_schema(
    input_csv_path: str,
    schema_path: str | None = None,
    context: str = "",
    min_accept: float = 0.55,
    ambiguous_delta: float = 0.08,
):
    # Load raw CSV text
    raw_csv = Path(input_csv_path).read_text(encoding="utf-8")

    # Repair headers + load into DataFrame
    df, source_cols, placeholder_added = read_csv_with_placeholders(raw_csv)
    print(f"[SERVICE] Loaded {len(df)} rows, columns: {source_cols}")
    if placeholder_added:
        print("[SERVICE] Header placeholders were added.")

    # Load schema (None → discovery mode, but here we demo schema mode)
    schema = load_schema(schema_path)
    if schema is None:
        raise ValueError("This example expects a schema_path; pass one in.")

    target_fields = [f.name for f in schema.fields]
    print(f"[SERVICE] Loaded schema '{schema.name}' with fields: {target_fields}")

    # Embeddings + mapping
    embedder = Embedder()
    mapping, report = compute_mapping(
        df,
        source_cols=source_cols,
        schema=schema,
        embedder=embedder,
        context=context,
        min_accept=min_accept,
        ambiguous_delta=ambiguous_delta,
    )

    print("[SERVICE] Mapping (raw → schema):")
    for raw, field in mapping.items():
        print(f"  {raw!r} -> {field!r}")

    # Apply mapping
    mapped_df = apply_mapping_locally(df, mapping, target_fields)

    return mapped_df, report


if __name__ == "__main__":
    mapped_df, report = map_csv_to_schema(
        input_csv_path="examples/sample.csv",
        schema_path="schemas/example_schema.yaml",
        context="Business case: Example customer transactions dataset.",
    )

    # Show mapped DataFrame
    print("\n[SERVICE] Mapped DataFrame:")
    print(mapped_df.head())

    # Save report for inspection
    Path("examples/service_report.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )
    print("\n[SERVICE] Wrote examples/service_report.json")
