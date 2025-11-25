# examples/api_client_example.py
"""
Example client that calls the csv-ai-mapper FastAPI endpoint.

You can use this to show how another internal service would integrate
with the API version of the tool.
"""

import json
from pathlib import Path

import requests


def call_schema_mode():
    url = "http://localhost:8000/schema-map"

    files = {
        "file": ("hr_employees.csv", Path("examples/hr_employees.csv").read_bytes(), "text/csv"),
        "schema_file": (
            "hr_employees.yaml",
            Path("schemas/hr_employees.yaml").read_bytes(),
            "application/x-yaml",
        ),
    }

    data = {
        "context": "Business case: HR employee master data extracted from HRIS.",
        "min_accept": "0.55",
        "ambiguous_delta": "0.08",
    }

    resp = requests.post(url, files=files, data=data)
    resp.raise_for_status()
    result = resp.json()

    print("\n[API CLIENT] Schema Mode result keys:", list(result.keys()))
    print("[API CLIENT] Mode:", result.get("mode"))
    print("[API CLIENT] First 200 chars of mapped CSV:")
    print(result.get("mapped_csv", "")[:200])

    # Save report if present
    if "report" in result:
        Path("examples/api_hr_report.json").write_text(
            json.dumps(result["report"], indent=2),
            encoding="utf-8",
        )
        print("[API CLIENT] Wrote examples/api_hr_report.json")


def call_discovery_mode():
    url = "http://localhost:8000/schema-map"

    files = {
        "file": (
            "logistics_orders.csv",
            Path("examples/logistics_orders.csv").read_bytes(),
            "text/csv",
        ),
        # no schema_file
    }

    data = {
        "context": "Business case: Outbound warehouse shipments dataset.",
        "min_accept": "0.55",       # ignored in discovery mode
        "ambiguous_delta": "0.08",  # ignored in discovery mode
    }

    resp = requests.post(url, files=files, data=data)
    resp.raise_for_status()
    result = resp.json()

    print("\n[API CLIENT] Discovery Mode result keys:", list(result.keys()))
    print("[API CLIENT] Mode:", result.get("mode"))
    print("[API CLIENT] First 200 chars of repaired CSV:")
    print(result.get("repaired_csv", "")[:200])

    if "suggested_schema" in result:
        Path("examples/api_logistics_suggested_schema.json").write_text(
            json.dumps(result["suggested_schema"], indent=2),
            encoding="utf-8",
        )
        print("[API CLIENT] Wrote examples/api_logistics_suggested_schema.json")


if __name__ == "__main__":
    print("[API CLIENT] Calling Schema Mode example...")
    call_schema_mode()

    print("\n[API CLIENT] Calling Discovery Mode example...")
    call_discovery_mode()
