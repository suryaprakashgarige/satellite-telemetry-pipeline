# scripts/verify_pipeline.py
import requests
import time
import random
import uuid
from datetime import datetime

INGEST_URL = "http://localhost:8000/ingest"
QUERY_URL = "http://localhost:8002/telemetry"

def generate_telemetry():
    return {
        "satellite_id": f"SAT-{random.randint(100, 999)}",
        "parameter": random.choice(["battery_voltage", "cpu_temp", "solar_panel_current"]),
        "value": round(random.uniform(10.0, 50.0), 2),
        "unit": "V" if "voltage" in "battery_voltage" else "C" if "temp" in "cpu_temp" else "A"
    }

def verify():
    print("🚀 Starting Pipeline Verification...")
    
    # 1. Generate and Ingest Data
    test_data = generate_telemetry()
    print(f"📡 Ingesting telemetry for {test_data['satellite_id']}...")
    
    try:
        response = requests.post(INGEST_URL, json=test_data)
        response.raise_for_status()
        print(f"✅ Ingestion accepted: {response.json()}")
    except Exception as e:
        print(f"❌ Ingestion failed: {e}")
        return

    # 2. Wait for processing (Ingest -> Kafka -> Flink -> Kafka -> Sink -> DB)
    wait_time = 15
    print(f"⏳ Waiting {wait_time} seconds for processing...")
    time.sleep(wait_time)

    # 3. Query the API
    print(f"🔍 Querying telemetry for {test_data['satellite_id']}...")
    try:
        params = {"satellite_id": test_data["satellite_id"]}
        response = requests.get(QUERY_URL, params=params)
        response.raise_for_status()
        results = response.json()
        
        if not results:
            print("❌ No data found in the database.")
            return

        latest = results[0]
        print(f"📈 Found data in DB: {latest}")
        
        # 4. Validate
        if latest["satellite_id"] == test_data["satellite_id"] and \
           latest["parameter"] == test_data["parameter"] and \
           abs(latest["value"] - test_data["value"]) < 0.01:
            print("✨ PIPELINE VERIFIED SUCCESSFULLY!")
        else:
            print("⚠️ Data mismatch! Pipeline might be lagging or corrupted.")
            
    except Exception as e:
        print(f"❌ Query failed: {e}")

if __name__ == "__main__":
    verify()
