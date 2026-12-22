# Lumos backend — FastAPI + Alembic (Python 3.12)
FROM python:3.12-slim

WORKDIR /app

# Create a non-root user so the container never runs as uid 0 in production.
RUN groupadd --system lumos && useradd --system --gid lumos --home /app lumos

# Install dependencies first (layer cache survives code changes)
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

COPY backend/ backend/
COPY alembic/ alembic/
COPY alembic.ini .

# Own /app and pre-create writable cache + data directories before dropping root,
# because earlier COPY layers create /app and /app/backend owned by root.
RUN mkdir -p /app/backend/.cache /app/.cache /data && chown -R lumos:lumos /app /data

USER lumos

EXPOSE 8000

# Apply migrations, then start the API
CMD ["sh", "-c", "alembic upgrade head && uvicorn backend.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips=*"]
