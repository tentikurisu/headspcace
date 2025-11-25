# csv_ai_mapper/schema.py
import json
import os
from dataclasses import dataclass
from typing import List, Optional

import yaml


@dataclass
class SchemaField:
    name: str
    description: str = ""
    type: Optional[str] = None  # string, float, date, etc.


@dataclass
class Schema:
    name: str
    fields: List[SchemaField]


def load_schema(schema_path: Optional[str]) -> Optional[Schema]:
    """
    Load a schema from YAML or JSON.

    If schema_path is None or empty, return None and let the caller
    switch to 'discovery' behaviour.
    """
    if not schema_path:
        return None

    if schema_path.lower().endswith((".yaml", ".yml")):
        with open(schema_path, "r", encoding="utf-8") as f:
            raw = yaml.safe_load(f)
    else:
        with open(schema_path, "r", encoding="utf-8") as f:
            raw = json.load(f)

    name = raw.get("name", os.path.basename(schema_path))

    fields: List[SchemaField] = []
    if isinstance(raw.get("fields"), list):
        if raw["fields"] and isinstance(raw["fields"][0], str):
            # fields: ["a", "b", "c"]
            fields = [SchemaField(name=fn) for fn in raw["fields"]]
        else:
            # fields: [{name, description, type}, ...]
            for f in raw["fields"]:
                fields.append(
                    SchemaField(
                        name=f.get("name"),
                        description=f.get("description", "") or "",
                        type=f.get("type"),
                    )
                )
    else:
        # Fallback: treat top-level keys as field names
        for k in raw.keys():
            if k != "name":
                fields.append(SchemaField(name=k))

    if not fields:
        raise ValueError(f"No fields found in schema file: {schema_path}")

    return Schema(name=name, fields=fields)
