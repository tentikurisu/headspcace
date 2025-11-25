Headspace

Semantic CSV Understanding — Local, Deterministic, Offline

Headspace is a local CSV processing tool that uses sentence embeddings (MiniLM) to:

repair broken or missing headers

map CSV columns into user-provided schemas

or infer a schema automatically (schema discovery mode)

The system is fully self-contained, runs offline, and requires no cloud or external LLMs.
It can be used as a CLI tool, Python library, or local API service.

Key Features

Header repair (missing, blank, Excel-corrupted, or misaligned columns)

Local embedding-based column understanding

Schema Mapping Mode (map CSV → schema)

Schema Discovery Mode (generate schema when none exists)

Business context injection for better semantic accuracy

Deterministic scoring and ambiguity reporting

CLI, API, Docker, and Python library support

All configuration stored locally (schemas, contexts, domains)

Quickstart
Install dependencies:
pip install -r requirements.txt

Basic schema mapping:
python -m csv_ai_mapper schema-map \
  --input examples/sample.csv \
  --schema schemas/example_schema.yaml \
  --output-csv examples/sample_mapped.csv \
  --context-file contexts/context.txt

Schema discovery:
python -m csv_ai_mapper schema-map \
  --input examples/logistics_orders.csv \
  --output-csv examples/logistics_orders_repaired.csv \
  --report-json examples/logistics_discovery.json \
  --context-file contexts/context_logistics.txt


CLI Usage
Run all examples (recommended)

PowerShell:

.\run_cli_examples.ps1


CMD:

run_cli_examples.cmd

Schema Mapping (one-line example)
python -m csv_ai_mapper schema-map \
  --input examples/hr_employees.csv \
  --schema schemas/hr_employees.yaml \
  --output-csv examples/hr_employees_mapped.csv \
  --context-file contexts/context_hr.txt

Discovery Mode (one-line example)
python -m csv_ai_mapper schema-map \
  --input examples/logistics_orders.csv \
  --output-csv examples/logistics_orders_repaired.csv \
  --context-file contexts/context_logistics.txt

API Usage
Start the API service:
python -m csv_ai_mapper serve-api --host 0.0.0.0 --port 8000


Interactive API documentation:

http://localhost:8000/docs

Run the API client example:
python examples/api_client_example.py


Outputs are written to:

examples/api_hr_report.json
examples/api_logistics_suggested_schema.json

Manual API call (schema mode):
curl -X POST "http://localhost:8000/schema-map" \
  -F "file=@examples/hr_employees.csv" \
  -F "schema_file=@schemas/hr_employees.yaml" \
  -F "context=HR data import"

Manual API call (discovery mode):
curl -X POST "http://localhost:8000/schema-map" \
  -F "file=@examples/logistics_orders.csv" \
  -F "context=Outbound logistics export"

Docker Usage
Build:
docker build -t headspace .

CLI via Docker:
docker run --rm -v ${PWD}:/data headspace \
  schema-map --input /data/examples/sample.csv \
             --schema /data/schemas/example_schema.yaml \
             --output-csv /data/examples/sample_mapped_docker.csv \
             --context-file /data/contexts/context.txt

API via Docker:
docker run --rm -p 8000:8000 headspace serve-api

Limitations

While effective and deterministic, embedding-based semantic analysis has boundaries:

Cannot infer meaning where no semantic signal exists (e.g. random IDs)

Weak on purely numeric fields with no textual context

Requires multiple sample rows for reliable inference

Cannot interpret relationships between columns (e.g. amount + currency pairs)

Ambiguous or very similar schema fields may require human review

Mixed-type columns reduce semantic clarity

Quality of schema descriptions and context influences accuracy

Headspace replaces LLM prompt-guessing with deterministic semantic scoring.
