# scripts/load-generator/load_gen.py
import asyncio
import random
import time
import httpx
import argparse
from datetime import datetime

async def send_telemetry(client, url, satellite_id):
    parameters = ["battery_voltage", "cpu_temp", "solar_panel_current", "gyro_x", "gyro_y", "gyro_z"]
    units = {"battery_voltage": "V", "cpu_temp": "C", "solar_panel_current": "A", "gyro_x": "deg/s", "gyro_y": "deg/s", "gyro_z": "deg/s"}
    
    param = random.choice(parameters)
    data = {
        "satellite_id": satellite_id,
        "timestamp": int(time.time() * 1000),
        "parameter": param,
        "value": random.uniform(0, 100) if "temp" in param else random.uniform(0, 30),
        "unit": units[param]
    }
    
    try:
        response = await client.post(url, json=data)
        return response.status_code
    except Exception as e:
        return f"Error: {e}"

async def main(args):
    url = f"{args.url}/ingest"
    satellite_ids = [f"SAT-{i:04d}" for i in range(1, 11)]
    
    print(f"Starting load generator targeting {url}")
    print(f"Rate: {args.rate} msgs/sec | Duration: {args.duration}s")
    
    async with httpx.AsyncClient(limits=httpx.Limits(max_keepalive_connections=100, max_connections=200)) as client:
        start_time = time.time()
        count = 0
        
        while time.time() - start_time < args.duration:
            batch_start = time.time()
            tasks = []
            for _ in range(args.rate):
                sid = random.choice(satellite_ids)
                tasks.append(send_telemetry(client, url, sid))
            
            results = await asyncio.gather(*tasks)
            count += len(results)
            
            # Simple rate limiting
            elapsed = time.time() - batch_start
            if elapsed < 1.0:
                await asyncio.sleep(1.0 - elapsed)
            
            if count % (args.rate * 5) == 0:
                print(f"[{datetime.now().isoformat()}] Sent {count} messages...")

    print(f"Finished. Sent {count} messages in {time.time() - start_time:.2f}s")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Satellite Telemetry Load Generator")
    parser.add_argument("--url", default="http://localhost:8000", help="Ingestion service URL")
    parser.add_argument("--rate", type=int, default=100, help="Messages per second")
    parser.add_argument("--duration", type=int, default=60, help="Duration in seconds")
    
    args = parser.parse_args()
    asyncio.run(main(args))
