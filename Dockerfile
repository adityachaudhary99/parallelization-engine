# Stage 1: Builder
FROM python:3.11-slim AS builder

WORKDIR /build

RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc g++ && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Stage 2: Runtime
FROM python:3.11-slim

RUN useradd -m -u 1000 -s /bin/bash celeryuser

WORKDIR /app

COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

COPY --chown=celeryuser:celeryuser . .

RUN mkdir -p /app/logs && chown -R celeryuser:celeryuser /app/logs

USER celeryuser

HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD python scripts/healthcheck.py || exit 1

CMD ["celery", "-A", "src.celery_app:app", "worker", \
     "--loglevel=info", "--without-gossip", "--without-mingle"]
