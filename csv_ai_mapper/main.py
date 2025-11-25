# csv_ai_mapper/main.py
import argparse
import json

from .embeddings import Embedder, DEFAULT_MODEL_NAME
from .mapping import compute_mapping, apply_mapping_locally
from .repair import read_csv_with_placeholders
from .schema import load_schema
from .discovery import discover_schema_from_dataframe


def main():
    parser = argparse.ArgumentParser(
        description="Local AI CSV schema mapper using embeddings (schema optional)."
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # -------- schema-map command --------
    schema_map = subparsers.add_parser(
        "schema-map",
        help=(
            "Map CSV headers to a schema using embeddings (if schema provided), "
            "or suggest a schema from the CSV (if no schema provided)."
        ),
    )
    schema_map.add_argument("--input", "-i", required=True, help="Input CSV file path")

    schema_map.add_argument(
        "--schema",
        "-s",
        help="Schema YAML/JSON file path (optional). "
             "If omitted, the tool will suggest a schema based on the CSV.",
    )

    schema_map.add_argument(
        "--output-csv", "-o", required=True, help="Output CSV file path"
    )
    schema_map.add_argument(
        "--report-json",
        "-r",
        help="Optional JSON report path with scores/ambiguities/schema suggestion",
    )

    # business context: either inline string or file
    schema_map.add_argument(
        "--context",
        help="Optional free-text business context to guide embeddings / descriptions "
             "(e.g. 'E-commerce orders exported from system X').",
        default="",
    )
    schema_map.add_argument(
        "--context-file",
        help="Optional path to a text file containing business context. "
             "If provided, takes precedence over --context.",
    )

    schema_map.add_argument(
        "--model", "-m", default=DEFAULT_MODEL_NAME, help="Embedding model name"
    )
    schema_map.add_argument(
        "--min-accept",
        type=float,
        default=0.55,
        help="Min combined score to accept mapping (otherwise 'unmapped').",
    )
    schema_map.add_argument(
        "--ambiguous-delta",
        type=float,
        default=0.08,
        help="If best and second-best are within this, mark as 'ambiguous'.",
    )

    # -------- serve-api command --------
    serve_api = subparsers.add_parser(
        "serve-api",
        help="Run the csv-ai-mapper HTTP API (FastAPI) for interactive / microservice use.",
    )
    serve_api.add_argument(
        "--host",
        default="0.0.0.0",
        help="Host interface to bind (default: 0.0.0.0)",
    )
    serve_api.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to listen on (default: 8000)",
    )
    serve_api.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload (useful in local development, not in Docker prod).",
    )

    args = parser.parse_args()

    if args.command == "schema-map":
        run_schema_map(args)
    elif args.command == "serve-api":
        run_api(args)
    else:
        parser.error("Unknown command")


def run_schema_map(args):
    # Determine business context
    context = args.context or ""
    if args.context_file:
        with open(args.context_file, "r", encoding="utf-8") as f:
            context = f.read()
    print(f"[INFO] Using context: {'<none>' if not context else (context[:80] + '...')}")

    # Load raw CSV
    with open(args.input, "r", encoding="utf-8") as f:
        raw_csv = f.read()

    df, source_cols, placeholder_added = read_csv_with_placeholders(raw_csv)
    print(f"[INFO] Loaded CSV with {len(df)} rows and columns: {source_cols}")
    if placeholder_added:
        print("[INFO] Missing/blank headers detected. Placeholders added.")

    # Attempt to load schema (may be None)
    schema = load_schema(args.schema)

    if schema is None:
        # -----------------------
        # DISCOVERY MODE
        # -----------------------
        print("[INFO] No schema provided. Running in discovery mode.")
        discovered = discover_schema_from_dataframe(df, context=context)
        target_fields = [f.name for f in discovered.fields]

        # In discovery mode, we don't remap columns; we just output the repaired CSV
        out_df = df[target_fields]
        out_df.to_csv(args.output_csv, index=False)
        print(f"[INFO] Wrote repaired CSV (no remapping) to {args.output_csv}")

        report = {
            "mode": "discovery",
            "summary": {
                "total_columns": len(target_fields),
            },
            "suggested_schema": {
                "name": discovered.name,
                "fields": [
                    {
                        "name": f.name,
                        "type": f.type,
                        "description": f.description,
                    }
                    for f in discovered.fields
                ],
            },
        }

        if args.report_json:
            with open(args.report_json, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=2)
            print(f"[INFO] Wrote discovery report (suggested schema) to {args.report_json}")
        return

    # -----------------------
    # SCHEMA MODE
    # -----------------------
    target_fields = [f.name for f in schema.fields]
    print(f"[INFO] Loaded schema '{schema.name}' with fields: {target_fields}")

    embedder = Embedder(model_name=args.model)
    mapping, report = compute_mapping(
        df,
        source_cols=source_cols,
        schema=schema,
        embedder=embedder,
        context=context,
        min_accept=args.min_accept,
        ambiguous_delta=args.ambiguous_delta,
    )

    print("[INFO] Mapping result (raw → schema):")
    for raw, field in mapping.items():
        print(f"  {raw!r} -> {field!r}")

    out_df = apply_mapping_locally(df, mapping, target_fields)
    out_df.to_csv(args.output_csv, index=False)
    print(f"[INFO] Wrote mapped CSV to {args.output_csv}")

    report["mode"] = "schema"
    report["schema_name"] = schema.name

    if args.report_json:
        with open(args.report_json, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print(f"[INFO] Wrote mapping report to {args.report_json}")


def run_api(args):
    import uvicorn

    # Run FastAPI app defined in csv_ai_mapper.api:app
    uvicorn.run(
        "csv_ai_mapper.api:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
    )
