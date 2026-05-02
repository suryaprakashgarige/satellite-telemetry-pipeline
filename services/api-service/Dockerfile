# services/api-service/Dockerfile
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY services/api-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY services/api-service/ .

ENV DATABASE_URL=postgresql://postgres:postgres@timescaledb:5432/postgres

EXPOSE 8002

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8002"]
