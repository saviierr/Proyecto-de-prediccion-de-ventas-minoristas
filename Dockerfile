FROM python:3.13-slim

# libgomp1 es requerido en runtime por LightGBM (libgomp.so.1)
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY src/ ./src/
COPY data/reference/ ./data/reference/
COPY data/processed/ ./data/processed/
COPY models/ ./models/

ENV PORT=8000
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import os,urllib.request; urllib.request.urlopen(f'http://localhost:{os.environ.get(\"PORT\",\"8000\")}/health').read()" || exit 1

CMD uvicorn app.api:app --host 0.0.0.0 --port ${PORT}
