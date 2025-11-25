🚀 CSV-AI-Mapper
Local, Offline, Embedding-Powered CSV Semantic Mapping Tool

This tool repairs CSV headers, maps columns into user-provided schemas, or infers new schemas — entirely offline using local sentence-transformer embeddings, no cloud or external LLMs.

It works as:

🖥 CLI tool

🌐 API microservice

📦 Python library

🐳 Docker container

Built for internal teams, CI/CD pipelines, data engineers, and secure/offline environments.

⭐ Quickstart
1. Install dependencies:
pip install -r requirements.txt

2. Run a simple schema-mapping command:
python -m csv_ai_mapper schema-map \
  --input examples/sample.csv \
  --schema schemas/example_schema.yaml \
  --output-csv examples/sample_mapped.csv \
  --context-file contexts/context.txt

3. Run schema discovery mode:
python -m csv_ai_mapper schema-map \
  --input examples/logistics_orders.csv \
  --output-csv examples/logistics_orders_repaired.csv \
  --report-json examples/logistics_discovery.json \
  --context-file contexts/context_logistics.txt

📂 Project Structure
csv-ai-mapper/
│
├── csv_ai_mapper/           # Core library / CLI / API
├── examples/                # Sample CSV inputs + generated outputs
│   ├── sample.csv
│   ├── hr_employees.csv
│   └── logistics_orders.csv
│
├── schemas/                 # Example schemas (YAML)
│   ├── example_schema.yaml
│   ├── hr_employees.yaml
│   └── logistics_orders.yaml
│
├── contexts/                # Business context text files
│   ├── context.txt
│   ├── context_hr.txt
│   └── context_logistics.txt
│
├── run_cli_examples.ps1     # Demo: run all CLI examples (PowerShell)
├── run_cli_examples.cmd     # Demo: run all CLI examples (CMD)
├── run_api_client.ps1       # Demo: run API client examples
├── run_all_examples.py      # Library-powered examples
└── README.md

💡 Features
✔ 1. Local semantic matching

Uses a fast local MiniLM embedding model to match CSV headers + sample values with schema fields + descriptions.

✔ 2. Schema Mode

Provide a schema → get a mapped CSV with confidence scores and ambiguity flags.

✔ 3. Discovery Mode

No schema? No problem.
The tool infers a schema, proposes column names & types, and repairs the CSV.

✔ 4. Context-aware matching

Extra "business context" text improves similarity scoring.

✔ 5. Embeddings + heuristics = explainable AI

Deterministic, debuggable, offline — not dependent on LLM guesswork.

✔ 6. Works everywhere

✔ Local
✔ CI/CD
✔ Kubernetes
✔ Air-gapped networks
✔ Windows/Mac/Linux
✔ Docker

🖥️ 1. Running the CLI examples
PowerShell:
.\run_cli_examples.ps1

CMD:
run_cli_examples.cmd


This runs:

sample.csv → schema mapping + discovery

hr_employees.csv → schema mapping + discovery

logistics_orders.csv → schema mapping + discovery

Outputs appear in examples/.

⚡ 2. One-Line CLI Usage
Schema Mode
python -m csv_ai_mapper schema-map --input examples/hr_employees.csv --schema schemas/hr_employees.yaml --output-csv examples/hr_employees_mapped.csv --report-json examples/hr_employees_report.json --context-file contexts/context_hr.txt

Discovery Mode
python -m csv_ai_mapper schema-map --input examples/logistics_orders.csv --output-csv examples/logistics_orders_repaired.csv --report-json examples/logistics_orders_discovery.json --context-file contexts/context_logistics.txt

🌐 3. Running the API Service

Start the FastAPI server:

python -m csv_ai_mapper serve-api --host 0.0.0.0 --port 8000


Open interactive docs:

👉 http://localhost:8000/docs

🧪 4. Running the API Example Client

In a second terminal:

python examples/api_client_example.py


Outputs:

examples/api_hr_report.json
examples/api_logistics_suggested_schema.json

🔧 5. Manual API Usage
Schema Mode (curl)
curl -X POST "http://localhost:8000/schema-map" \
  -F "file=@examples/hr_employees.csv" \
  -F "schema_file=@schemas/hr_employees.yaml" \
  -F "context=HR dataset"

Discovery Mode (curl)
curl -X POST "http://localhost:8000/schema-map" \
  -F "file=@examples/logistics_orders.csv" \
  -F "context=Outbound logistics"

🐳 6. Docker Usage
Build:
docker build -t csv-ai-mapper .

CLI through Docker:
docker run --rm -v ${PWD}:/data csv-ai-mapper \
  schema-map --input /data/examples/sample.csv \
    --schema /data/schemas/example_schema.yaml \
    --output-csv /data/examples/sample_mapped_docker.csv \
    --context-file /data/contexts/context.txt

API through Docker:
docker run --rm -p 8000:8000 csv-ai-mapper serve-api

🧠 Architecture Overview
                +---------------------------+
                |   csv-ai-mapper CLI/API   |
                +---------------------------+
                               |
                               v
                  +-------------------------+
                  |   CSV Preprocessing     |
                  | - header repair         |
                  | - placeholder detection |
                  +-------------------------+
                               |
                               v
                   +-----------------------+
                   | Local Embedding Model |
                   |  (MiniLM / Sentence-  |
                   |    Transformers)      |
                   +-----------------------+
                               |
                +--------------+---------------+
                |                              |
                v                              v
     +----------------------+       +------------------------+
     |   Schema Mode        |       |   Discovery Mode       |
     | - match columns      |       | - infer column roles   |
     | - apply mapping      |       | - generate schema      |
     +----------------------+       +------------------------+
                |                              |
                v                              v
       +------------------+           +------------------+
       | Mapped CSV       |           | Repaired CSV     |
       | JSON report      |           | Suggested schema |
       +------------------+           +------------------+

🔍 How This Differs from the Original Lambda Version
Feature	Original Lambda	CSV-AI-Mapper
AI engine	Claude (LLM guessing)	Local embeddings (deterministic)
Cloud dependency	Heavy (S3, Lambda, Bedrock)	None (offline)
Deployment	Lambda-only	CLI, API, Python, Docker
Schema	Hard-coded	User-provided (YAML/JSON)
Business context	Injected into prompt	Structured param
Deterministic?	❌ No	✔ Yes
Explainable?	❌ No	✔ Yes (scores)
Schema discovery	❌ No	✔ Yes
Costs	AWS charges	Free local
Data privacy	Goes to Bedrock	Never leaves machine
Extendability	Hard	Easy: edit schemas/contexts

Short version:

The Lambda used an LLM in the cloud to “guess”.
This tool uses embeddings locally to “understand”.

🏁 Summary

CSV-AI-Mapper is a portable, auditable, extensible, and AI-powered column-mapping component.

You can run it:

from the command line

inside CI/CD

as an internal microservice

as a local library

inside Docker

completely offline

It is designed to help multiple teams easily clean, normalize, and map their CSV data.