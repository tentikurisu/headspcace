FROM python:3.11-slim

WORKDIR /app

# System deps (for pandas etc.)
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy source and example assets
COPY csv_ai_mapper/ /app/csv_ai_mapper/
COPY schemas/ /app/schemas/
COPY examples/ /app/examples/
COPY context.txt /app/context.txt

# Preload embedding model so runtime can be fully offline
RUN python -c "from sentence_transformers import SentenceTransformer; \
    SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"

# Default: run CLI
ENTRYPOINT ["python", "-m", "csv_ai_mapper"]
