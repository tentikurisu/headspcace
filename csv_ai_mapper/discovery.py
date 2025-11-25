# csv_ai_mapper/discovery.py
from typing import List

import pandas as pd

from .schema import Schema, SchemaField


def _infer_type(series: pd.Series) -> str:
    """
    Very simple type inference:
    - try int
    - try float
    - try datetime
    - else string
    """
    s = series.dropna()

    if s.empty:
        return "string"

    # int?
    try:
        s.astype(int)
        return "integer"
    except Exception:
        pass

    # float?
    try:
        s.astype(float)
        return "float"
    except Exception:
        pass

    # datetime?
    try:
        pd.to_datetime(s, errors="raise")
        return "date"
    except Exception:
        pass

    return "string"


def discover_schema_from_dataframe(
    df: pd.DataFrame,
    context: str = "",
    name: str = "auto_discovered_schema",
) -> Schema:
    """
    Build a Schema suggestion from the dataframe's columns + inferred types.
    This is used when the user does not provide a schema file.
    """
    fields: List[SchemaField] = []
    for col in df.columns:
        inferred_type = _infer_type(df[col])
        desc = "Autodetected field based on data profile."
        if context:
            desc += f" Context: {context}"
        fields.append(SchemaField(name=col, type=inferred_type, description=desc))

    return Schema(name=name, fields=fields)
