# services/ingestion-service/main.py
import os
import json
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from confluent_kafka import avro
from confluent_kafka.avro import AvroProducer
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

app = FastAPI(title="Satellite Telemetry Ingestion Service")

# OpenTelemetry Setup
trace.set_tracer_provider(TracerProvider())
tracer = trace.get_tracer(__name__)
otlp_exporter = OTLPSpanExporter(endpoint=os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://otel-collector:4317"), insecure=True)
span_processor = BatchSpanProcessor(otlp_exporter)
trace.get_tracer_provider().add_span_processor(span_processor)
FastAPIInstrumentor.instrument_app(app)

# Prometheus Metrics
INGESTION_COUNT = Counter("telemetry_ingestion_total", "Total telemetry packets ingested", ["status"])
INGESTION_LATENCY = Histogram("telemetry_ingestion_latency_seconds", "Latency of telemetry ingestion")

# Kafka Configuration
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
SCHEMA_REGISTRY_URL = os.getenv("SCHEMA_REGISTRY_URL", "http://localhost:8081")
TOPIC_RAW = os.getenv("TOPIC_RAW", "telemetry.raw")

# Load Avro Schema
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "../../schemas/telemetry.avsc")
with open(SCHEMA_PATH, "r") as f:
    schema_str = f.read()
    value_schema = avro.loads(schema_str)

# Kafka Producer Initialization
# Note: In production, we'd handle connection retries and lifecycle management properly
try:
    producer_config = {
        'bootstrap.servers': KAFKA_BOOTSTRAP_SERVERS,
        'schema.registry.url': SCHEMA_REGISTRY_URL,
        'acks': 'all',
        'retries': 5,
        'idempotence': True
    }
    producer = AvroProducer(producer_config, default_value_schema=value_schema)
except Exception as e:
    print(f"Failed to initialize Kafka Producer: {e}")
    producer = None

class TelemetryData(BaseModel):
    satellite_id: str
    timestamp: Optional[int] = None
    parameter: str
    value: float
    unit: str

@app.get("/health")
def health_check():
    return {"status": "healthy", "kafka_connected": producer is not None}

@app.get("/metrics")
def get_metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post("/ingest")
async def ingest_telemetry(data: TelemetryData, background_tasks: BackgroundTasks):
    with INGESTION_LATENCY.time():
        if not producer:
            INGESTION_COUNT.labels(status="error").inc()
            raise HTTPException(status_code=500, detail="Kafka producer not initialized")
        
        # Enrich data if timestamp is missing
        if data.timestamp is None:
            data.timestamp = int(datetime.utcnow().timestamp() * 1000)
        
        try:
            # Produce message to Kafka
            producer.produce(
                topic=TOPIC_RAW,
                value=data.dict(),
                key=data.satellite_id
            )
            producer.poll(0)
            
            INGESTION_COUNT.labels(status="success").inc()
            return {"status": "accepted", "satellite_id": data.satellite_id, "timestamp": data.timestamp}
        except Exception as e:
            INGESTION_COUNT.labels(status="error").inc()
            raise HTTPException(status_code=500, detail=f"Failed to produce message: {str(e)}")

@app.on_event("shutdown")
def shutdown_event():
    if producer:
        producer.flush()
