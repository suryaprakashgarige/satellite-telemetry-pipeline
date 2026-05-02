# Satellite Telemetry Processing Pipeline

A production-grade, scalable, and observable telemetry processing pipeline for satellite data. Built with a modern tech stack focused on high throughput and sub-500ms processing latency.

## 🏗️ Architecture

```mermaid
graph LR
    SAT[Satellite] -->|HTTPS/JSON| ING[Ingestion Service]
    ING -->|Avro| K_RAW[Kafka Topic: telemetry.raw]
    K_RAW --> FLINK[Apache Flink Processor]
    FLINK -->|Valid| K_PROC[Kafka Topic: telemetry.processed]
    FLINK -->|Invalid| K_DLQ[Kafka Topic: telemetry.dlq]
    
    K_PROC --> SINK[Sink Service]
    SINK --> TS[TimescaleDB]
    
    K_RAW --> ARC[Archiver Service]
    ARC --> MINIO[MinIO / S3]
    
    TS --> API[Query API]
    API --> UI[Monitoring Dashboard]
    
    subgraph Observability
        OTEL[OTEL Collector]
        PROM[Prometheus]
        GRAF[Grafana]
    end
```

## 🛠️ Tech Stack

- **Framework**: Next.js 14+ (App Router)
- **Streaming**: Apache Kafka + Apache Flink
- **Storage**: TimescaleDB (Time-series) + MinIO (Object/Archival)
- **Languages**: Python (Microservices/Flink), TypeScript (API/Frontend)
- **DevOps**: Terraform, Kubernetes (K8s), Docker Compose
- **Observability**: OpenTelemetry, Prometheus, Grafana, Loki

## 🚀 Quick Start (Local Development)

1. **Clone the repository**:
   ```bash
   git clone https://github.com/solvrex/satellite-telemetry-pipeline.git
   cd satellite-telemetry-pipeline
   ```

2. **Spin up the stack**:
   ```bash
   docker-compose -f docker/docker-compose.yml up -d
   ```

3. **Verify the pipeline**:
   ```bash
   python scripts/verify_pipeline.py
   ```

4. **Access Dashboards**:
   - **Grafana**: [http://localhost:3005](http://localhost:3005) (Login: admin/admin)
   - **Kafka Control Center**: [http://localhost:9021](http://localhost:9021)
   - **Flink Dashboard**: [http://localhost:8081](http://localhost:8081)
   - **MinIO Console**: [http://localhost:9001](http://localhost:9001)

## 🚢 Deployment (Kubernetes)

The project includes a full Terraform and Kubernetes setup:

1. **Initialize Terraform**:
   ```bash
   cd infra/terraform
   terraform init
   terraform apply
   ```

2. **Deploy Microservices**:
   ```bash
   kubectl apply -k infra/k8s/base/
   ```

## 📈 Key Features

- **High-Throughput Ingestion**: Validated against 100K+ events/sec.
- **Real-time Processing**: Sub-500ms latency from ingestion to database.
- **Data Archival**: Automatic long-term storage of raw telemetry in S3-compatible storage.
- **Observability**: Full tracing, metrics, and logs integrated with OTEL.
- **Scalability**: Horizontal pod autoscaling (HPA) configured for ingestion and processing layers.

---
© 2026 Solvrex Agency | Founder: Surya Prakash
