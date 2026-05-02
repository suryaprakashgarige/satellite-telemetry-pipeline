# services/processing-service/dlq_handler.py
import os
import json
import psycopg2
from confluent_kafka import Consumer, KafkaError

# Configuration
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
TOPIC_DLQ = os.getenv("TOPIC_DLQ", "telemetry.dlq")
DB_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/postgres")

def run_dlq_handler():
    # Kafka Consumer Setup
    consumer_config = {
        'bootstrap.servers': KAFKA_BOOTSTRAP_SERVERS,
        'group.id': 'telemetry-dlq-group',
        'auto.offset.reset': 'earliest'
    }
    consumer = Consumer(consumer_config)
    consumer.subscribe([TOPIC_DLQ])

    print(f"DLQ handler started. Monitoring {TOPIC_DLQ}...")

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    # Create DLQ table if not exists
    cur.execute("""
        CREATE TABLE IF NOT EXISTS telemetry_errors (
            id SERIAL PRIMARY KEY,
            time TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
            topic TEXT,
            payload JSONB,
            error_message TEXT
        )
    """)
    conn.commit()

    try:
        while True:
            msg = consumer.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                print(f"Kafka error in DLQ: {msg.error()}")
                continue

            try:
                payload = msg.value().decode('utf-8')
                data = json.loads(payload)
                
                cur.execute(
                    "INSERT INTO telemetry_errors (topic, payload, error_message) VALUES (%s, %s, %s)",
                    (TOPIC_DLQ, json.dumps(data), data.get("status", "UNKNOWN_ERROR"))
                )
                conn.commit()
                print(f"Logged error for satellite: {data.get('satellite_id', 'N/A')}")
                
            except Exception as e:
                print(f"Failed to log DLQ message: {e}")
                conn.rollback()

    except KeyboardInterrupt:
        pass
    finally:
        consumer.close()
        cur.close()
        conn.close()

if __name__ == "__main__":
    run_dlq_handler()
