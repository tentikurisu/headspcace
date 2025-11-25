# csv_ai_mapper/api.py
from __future__ import annotations

import json
import tempfile
from typing import Optional

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse

from .repair import read_csv_with_placeholders
from .schema import load_schema
from .discovery import discover_schema_from_dataframe
from .embeddings import Embedder
from .mapping import compute_mapping, apply_mapping_locally

app = FastAPI(
    title="csv-ai-mapper",
    description=(
        "Local AI-powered CSV schema mapper using embeddings.\n"
        "Schema is optional. With a schema: Schema Mode. Without: Discovery Mode."
    ),
    version="0.1.0",
)


@app.post("/schema-map")
async def schema_map_endpoint(
    file: UploadFile = File(..., description="Input CSV file"),
    schema_file: Optional[UploadFile] = File(
        None, description="Optional schema file (YAML/JSON)."
    ),
    context: str = Form(
        "",
        description="Optional business context string to guide embeddings / descriptions.",
    ),
    min_accept: float = Form(
        0.55,
        description="Min combined score to accept a mapping (Schema Mode).",
    ),
    ambiguous_delta: float = Form(
        0.08,
        description=(
            "If best and second-best scores are within this delta, mark as ambiguous "
            "(Schema Mode)."
        ),
    ),
):
    """
    Map CSV columns to a schema (if schema_file is provided) or suggest a schema
    (if no schema_file provided).

    Returns JSON with:
      - mode: "schema" or "discovery"
      - mapped_csv (Schema Mode) or repaired_csv (Discovery Mode)
      - mapping report or suggested schema
    """
    # 1) Read CSV
    raw_bytes = await file.read()
    raw_csv = raw_bytes.decode("utf-8", errors="replace")

    df, source_cols, placeholder_added = read_csv_with_placeholders(raw_csv)

    # 2) Handle optional schema file
    schema_path: Optional[str] = None
    if schema_file is not None:
        # we need a temporary file path because load_schema expects a path
        with tempfile.NamedTemporaryFile(delete=False, suffix=schema_file.filename or "") as tmp:
            tmp.write(await schema_file.read())
            tmp.flush()
            schema_path = tmp.name

    schema = load_schema(schema_path)

    # 3) Discovery mode (no schema)
    if schema is None:
        discovered = discover_schema_from_dataframe(df, context=context)
        target_fields = [f.name for f in discovered.fields]

        out_df = df[target_fields]
        repaired_csv = out_df.to_csv(index=False)

        response = {
            "mode": "discovery",
            "summary": {
                "total_columns": len(target_fields),
                "placeholder_headers_added": placeholder_added,
                "source_columns": source_cols,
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
            "repaired_csv": repaired_csv,
        }
        return JSONResponse(content=response)

    # 4) Schema mode
    target_fields = [f.name for f in schema.fields]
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

    mapped_df = apply_mapping_locally(df, mapping, target_fields)
    mapped_csv = mapped_df.to_csv(index=False)

    report["mode"] = "schema"
    report["schema_name"] = schema.name
    report["placeholder_headers_added"] = placeholder_added
    report["source_columns"] = source_cols

    response = {
        "mode": "schema",
        "mapped_csv": mapped_csv,
        "report": report,
    }
    return JSONResponse(content=response)
