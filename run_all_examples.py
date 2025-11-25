"""
Cross-platform runner for csv-ai-mapper examples.

This doesn't start the API server (that's still via CLI),
but it demonstrates library/microservice-style usage by
calling the core functions directly.
"""

from pathlib import Path
import json

from csv_ai_mapper.repair import read_csv_with_placeholders
from csv_ai_mapper.schema import load_schema
from csv_ai_mapper.embeddings import Embedder
from csv_ai_mapper.mapping import compute_mapping, apply_mapping_locally
from csv_ai_mapper.discovery import discover_schema_from_dataframe


ROOT = Path(__file__).parent


def run_schema_mode(csv_path: Path, schema_path: Path, context: str, output_prefix: str):
    raw_csv = csv_path.read_text(encoding="utf-8")
    df, source_cols, placeholder_added = read_csv_with_placeholders(raw_csv)

    schema = load_schema(str(schema_path))
    target_fields = [f.name for f in schema.fields]

    embedder = Embedder()
    mapping, report = compute_mapping(
        df,
        source_cols=source_cols,
        schema=schema,
        embedder=embedder,
        context=context,
    )

    mapped_df = apply_mapping_locally(df, mapping, target_fields)

    out_csv = ROOT / "examples" / f"{output_prefix}_mapped.csv"
    out_json = ROOT / "examples" / f"{output_prefix}_report_schema_mode.json"

    mapped_df.to_csv(out_csv, index=False)
    report["mode"] = "schema"
    report["schema_name"] = schema.name
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"[SCHEMA MODE] Wrote {out_csv} and {out_json}")


def run_discovery_mode(csv_path: Path, context: str, output_prefix: str):
    raw_csv = csv_path.read_text(encoding="utf-8")
    df, source_cols, placeholder_added = read_csv_with_placeholders(raw_csv)

    discovered = discover_schema_from_dataframe(df, context=context)
    target_fields = [f.name for f in discovered.fields]

    out_df = df[target_fields]

    out_csv = ROOT / "examples" / f"{output_prefix}_repaired.csv"
    out_json = ROOT / "examples" / f"{output_prefix}_report_discovery_mode.json"

    out_df.to_csv(out_csv, index=False)
    report = {
        "mode": "discovery",
        "summary": {
            "total_columns": len(target_fields),
            "placeholder_headers_added": placeholder_added,
        },
        "suggested_schema": {
            "name": discovered.name,
            "fields": [
                {"name": f.name, "type": f.type, "description": f.description}
                for f in discovered.fields
            ],
        },
    }
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"[DISCOVERY MODE] Wrote {out_csv} and {out_json}")


if __name__ == "__main__":
    examples_dir = ROOT / "examples"
    schemas_dir = ROOT / "schemas"

    print("=== Running library-based schema + discovery demos ===")

    # 1) Generic
    run_schema_mode(
        csv_path=examples_dir / "sample.csv",
        schema_path=schemas_dir / "example_schema.yaml",
        context="Business case: Example transactional dataset.",
        output_prefix="sample",
    )
    run_discovery_mode(
        csv_path=examples_dir / "sample.csv",
        context="Business case: Example transactional dataset.",
        output_prefix="sample",
    )

    # 2) HR employees
    run_schema_mode(
        csv_path=examples_dir / "hr_employees.csv",
        schema_path=schemas_dir / "hr_employees.yaml",
        context="Business case: HR employee master data.",
        output_prefix="hr_employees",
    )
    run_discovery_mode(
        csv_path=examples_dir / "hr_employees.csv",
        context="Business case: HR employee master data.",
        output_prefix="hr_employees",
    )

    # 3) Logistics orders
    run_schema_mode(
        csv_path=examples_dir / "logistics_orders.csv",
        schema_path=schemas_dir / "logistics_orders.yaml",
        context="Business case: outbound warehouse shipments.",
        output_prefix="logistics_orders",
    )
    run_discovery_mode(
        csv_path=examples_dir / "logistics_orders.csv",
        context="Business case: outbound warehouse shipments.",
        output_prefix="logistics_orders",
    )

    print("All library-based examples completed.")
