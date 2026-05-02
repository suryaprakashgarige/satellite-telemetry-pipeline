# scripts/replay.py
import os
import argparse
import pandas as pd
import boto3
from io import BytesIO
from confluent_kafka import Producer

# Configuration
MINIO_URL = os.getenv("MINIO_URL", "http://localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "minioadmin")
BUCKET_NAME = "telemetry-raw-archive"

def get_s3_client():
    return boto3.client(
        "s3",
        endpoint_url=MINIO_URL,
        aws_access_key_id=MINIO_ACCESS_KEY,
        aws_secret_access_key=MINIO_SECRET_KEY
    )

def replay_file(s3_client, file_key, kafka_brokers, topic):
    print(f"Replaying {file_key} to topic {topic}...")
    
    # Download file from MinIO
    response = s3_client.get_object(Bucket=BUCKET_NAME, Key=file_key)
    parquet_data = response['Body'].read()
    
    # Read Parquet
    df = pd.read_parquet(BytesIO(parquet_data))
    
    # Kafka Producer
    producer = Producer({'bootstrap.servers': kafka_brokers})
    
    count = 0
    for _, row in df.iterrows():
        # Convert row to dict
        data = row.to_dict()
        producer.produce(topic, value=str(data).encode('utf-8'), key=data['satellite_id'])
        count += 1
        
        if count % 100 == 0:
            producer.flush()
            print(f"Replayed {count} records...")
            
    producer.flush()
    print(f"Finished replaying {count} records from {file_key}.")

def list_files(s3_client):
    response = s3_client.list_objects_v2(Bucket=BUCKET_NAME)
    if 'Contents' not in response:
        print("No files found in archive.")
        return []
    return [obj['Key'] for obj in response['Contents']]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Satellite Telemetry Replay Tool")
    parser.add_argument("--file", help="Specific file to replay (optional)")
    parser.add_argument("--topic", default="telemetry.raw", help="Target Kafka topic")
    parser.add_argument("--brokers", default="localhost:9092", help="Kafka bootstrap servers")
    
    args = parser.parse_args()
    
    s3 = get_s3_client()
    
    if args.file:
        replay_file(s3, args.file, args.brokers, args.topic)
    else:
        files = list_files(s3)
        if files:
            print(f"Available files: {files}")
            # Replay the most recent one by default
            replay_file(s3, files[-1], args.brokers, args.topic)
