# services/processing-service/archiver_service.py
import os
import json
import pandas as pd
import boto3
from io import BytesIO
from datetime import datetime
from confluent_kafka import Consumer, KafkaError

# Configuration
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
TOPIC_RAW = os.getenv("TOPIC_RAW", "telemetry.raw")
MINIO_URL = os.getenv("MINIO_URL", "http://localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "minioadmin")
BUCKET_NAME = "telemetry-raw-archive"
BATCH_SIZE = 1000

# S3 Client for MinIO
s3 = boto3.client(
    "s3",
    endpoint_url=MINIO_URL,
    aws_access_key_id=MINIO_ACCESS_KEY,
    aws_secret_access_key=MINIO_SECRET_KEY
)

def ensure_bucket():
    try:
        s3.create_bucket(Bucket=BUCKET_NAME)
    except Exception:
        pass

def archive_to_minio(data_list):
    if not data_list:
        return
    
    df = pd.DataFrame(data_list)
    parquet_buffer = BytesIO()
    df.to_parquet(parquet_buffer, index=False)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"telemetry_{timestamp}.parquet"
    
    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=filename,
        Body=parquet_buffer.getvalue()
    )
    print(f"Archived {len(data_list)} records to {filename}")

def run_archiver():
    ensure_bucket()
    
    consumer_config = {
        'bootstrap.servers': KAFKA_BOOTSTRAP_SERVERS,
        'group.id': 'telemetry-archiver-group',
        'auto.offset.reset': 'earliest'
    }
    consumer = Consumer(consumer_config)
    consumer.subscribe([TOPIC_RAW])

    batch = []
    try:
        while True:
            msg = consumer.poll(1.0)
            if msg is None:
                if batch:
                    archive_to_minio(batch)
                    batch = []
                continue
            
            if msg.error():
                print(f"Kafka error: {msg.error()}")
                continue

            try:
                data = json.loads(msg.value().decode('utf-8'))
                batch.append(data)
                
                if len(batch) >= BATCH_SIZE:
                    archive_to_minio(batch)
                    batch = []
            except Exception as e:
                print(f"Error parsing message for archive: {e}")

    except KeyboardInterrupt:
        pass
    finally:
        consumer.close()

if __name__ == "__main__":
    run_archiver()
