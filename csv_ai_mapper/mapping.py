# csv_ai_mapper/mapping.py
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from rapidfuzz import fuzz

from .embeddings import Embedder
from .schema import Schema, SchemaField


@dataclass
class ColumnMatch:
    raw_column: str
    chosen_field: Optional[str]
    status: str               # "mapped", "ambiguous", "unmapped"
    best_score: float
    second_best_score: float
    candidates: List[dict]
    samples: List[str]


def build_column_text(header: str, samples: List[str], context: str = "") -> str:
    sample_str = "; ".join(samples[:10])
    return f"column name: {header}. sample values: {sample_str}. context: {context}"


def build_schema_text(field: SchemaField, context: str = "") -> str:
    return f"field name: {field.name}. description: {field.description}. context: {context}"


def compute_mapping(
    df: pd.DataFrame,
    source_cols: List[str],
    schema: Schema,
    embedder: Embedder,
    context: str = "",
    min_accept: float = 0.55,
    ambiguous_delta: float = 0.08,
) -> Tuple[Dict[str, Optional[str]], Dict]:
    """
    Compute a mapping from raw columns → schema fields using embeddings + name similarity.
    Returns:
      mapping: { raw_col: schema_field_or_null }
      report : detailed scores & ambiguous columns
    """

    # 1) Build texts for raw columns (include sample values)
    column_texts: List[str] = []
    column_samples: Dict[str, List[str]] = {}
    for col in source_cols:
        samples = df[col].dropna().astype(str).head(20).tolist()
        column_samples[col] = samples
        column_texts.append(build_column_text(col, samples, context=context))

    # 2) Build texts for schema fields
    schema_texts = [build_schema_text(f, context=context) for f in schema.fields]
    schema_names = [f.name for f in schema.fields]

    # 3) Embed everything
    raw_embs = embedder.encode(column_texts)          # shape: (num_raw, dim)
    schema_embs = embedder.encode(schema_texts)       # shape: (num_schema, dim)

    # 4) Cosine sim matrix
    raw_norm = raw_embs / np.linalg.norm(raw_embs, axis=1, keepdims=True)
    schema_norm = schema_embs / np.linalg.norm(schema_embs, axis=1, keepdims=True)
    sim_matrix = np.dot(raw_norm, schema_norm.T)      # (num_raw, num_schema)

    mapping: Dict[str, Optional[str]] = {}
    details = {
        "summary": {},
        "columns": [],
    }

    num_mapped = 0
    num_ambiguous = 0
    num_unmapped = 0

    for i, raw_col in enumerate(source_cols):
        row_sim = sim_matrix[i]  # shape: (num_schema,)
        embed_scores = row_sim.tolist()

        # name similarity (token sort ratio)
        name_scores = [
            fuzz.token_sort_ratio(raw_col.lower(), schema_name.lower()) / 100.0
            for schema_name in schema_names
        ]

        # combine
        combined_scores: List[float] = []
        for j in range(len(schema_names)):
            w_embed = 0.5
            w_name = 0.5
            score = w_embed * embed_scores[j] + w_name * name_scores[j]
            combined_scores.append(score)

        # rank schema fields by combined score
        sorted_indices = np.argsort(combined_scores)[::-1]
        best_idx = int(sorted_indices[0])
        best_score = float(combined_scores[best_idx])
        second_score = float(combined_scores[sorted_indices[1]]) if len(sorted_indices) > 1 else 0.0

        candidates = [
            {
                "schema_field": schema_names[idx],
                "score": float(combined_scores[idx]),
                "embed_score": float(embed_scores[idx]),
                "name_score": float(name_scores[idx]),
            }
            for idx in sorted_indices[:5]
        ]

        status = "mapped"
        chosen_field: Optional[str] = schema_names[best_idx]

        if best_score < min_accept:
            status = "unmapped"
            chosen_field = None
            num_unmapped += 1
        elif best_score - second_score < ambiguous_delta:
            status = "ambiguous"
            num_ambiguous += 1
        else:
            num_mapped += 1

        mapping[raw_col] = chosen_field

        details["columns"].append(
            {
                "raw_column": raw_col,
                "chosen_field": chosen_field,
                "status": status,
                "best_score": best_score,
                "second_best_score": second_score,
                "candidates": candidates,
                "samples": column_samples[raw_col][:5],
            }
        )

    details["summary"] = {
        "total_columns": len(source_cols),
        "mapped": num_mapped,
        "ambiguous": num_ambiguous,
        "unmapped": num_unmapped,
    }

    return mapping, details


def apply_mapping_locally(
    df: pd.DataFrame,
    mapping: Dict[str, Optional[str]],
    target_schema_fields: List[str],
    defaults: Optional[Dict[str, str]] = None,
) -> pd.DataFrame:
    """
    Apply embedding-based column mapping to the full dataframe, locally.
    mapping: raw_col -> schema_field_or_None
    """
    if defaults is None:
        defaults = {}

    rename_dict = {}
    for raw_col, schema_field in mapping.items():
        if schema_field:
            rename_dict[raw_col] = schema_field

    renamed = df.rename(columns=rename_dict)

    # ensure all target columns exist
    for col in target_schema_fields:
        if col not in renamed.columns:
            renamed[col] = defaults.get(col, "")

    out = renamed[target_schema_fields]
    return out
