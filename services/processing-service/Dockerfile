# services/processing-service/Dockerfile
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    librdkafka-dev \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY services/processing-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV KAFKA_BOOTSTRAP_SERVERS=kafka:29092
ENV DATABASE_URL=postgresql://postgres:postgres@timescaledb:5432/postgres
ENV MINIO_URL=http://minio:9000

# Default command can be overridden by docker-compose for different scripts
CMD ["python", "sink_service.py"]
