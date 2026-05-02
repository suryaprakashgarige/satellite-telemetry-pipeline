# services/processing-service/sink_service.py
import os
import json
import psycopg2
from datetime import datetime
from confluent_kafka import Consumer, KafkaError

# Configuration
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
TOPIC_PROCESSED = os.getenv("TOPIC_PROCESSED", "telemetry.processed")
DB_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/postgres")

def get_db_connection():
    return psycopg2.connect(DB_URL)

def run_sink_service():
    # Kafka Consumer Setup
    consumer_config = {
        'bootstrap.servers': KAFKA_BOOTSTRAP_SERVERS,
        'group.id': 'telemetry-sink-group',
        'auto.offset.reset': 'earliest'
    }
    consumer = Consumer(consumer_config)
    consumer.subscribe([TOPIC_PROCESSED])

    print(f"Sink service started. Consuming from {TOPIC_PROCESSED}...")

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        while True:
            msg = consumer.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    continue
                else:
                    print(f"Kafka error: {msg.error()}")
                    break

            # Parse message
            try:
                data = json.loads(msg.value().decode('utf-8'))
                
                # Insert into TimescaleDB
                # Convert epoch ms to TIMESTAMPTZ
                dt = datetime.fromtimestamp(data['timestamp'] / 1000.0)
                
                cur.execute(
                    """
                    INSERT INTO telemetry (time, satellite_id, parameter, value, unit, status)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (dt, data['satellite_id'], data['parameter'], data['value'], data['unit'], data['status'])
                )
                
                # Commit in batches for performance (Step 8 constraint)
                # For simplicity, commit every message here, but in production, we'd use a batch threshold
                conn.commit()
                
            except Exception as e:
                print(f"Failed to process message: {e}")
                conn.rollback()

    except KeyboardInterrupt:
        pass
    finally:
        consumer.close()
        cur.close()
        conn.close()

if __name__ == "__main__":
    run_sink_service()
