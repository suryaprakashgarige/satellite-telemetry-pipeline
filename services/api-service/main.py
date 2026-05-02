# services/api-service/main.py
import os
import psycopg2
from typing import List, Optional
from fastapi import FastAPI, Query, HTTPException
from pydantic import BaseModel
from datetime import datetime

app = FastAPI(title="Satellite Telemetry Query API")

# Configuration
DB_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/postgres")

def get_db_connection():
    return psycopg2.connect(DB_URL)

class TelemetryResponse(BaseModel):
    time: datetime
    satellite_id: str
    parameter: str
    value: float
    unit: str
    status: str

@app.get("/health")
def health_check():
    try:
        conn = get_db_connection()
        conn.close()
        return {"status": "healthy", "db_connected": True}
    except Exception as e:
        return {"status": "unhealthy", "db_connected": False, "error": str(e)}

@app.get("/telemetry", response_model=List[TelemetryResponse])
def get_telemetry(
    satellite_id: Optional[str] = None,
    parameter: Optional[str] = None,
    start: Optional[datetime] = None,
    end: Optional[datetime] = None,
    limit: int = Query(100, le=1000),
    offset: int = 0
):
    conn = get_db_connection()
    cur = conn.cursor()
    
    query = "SELECT time, satellite_id, parameter, value, unit, status FROM telemetry WHERE 1=1"
    params = []
    
    if satellite_id:
        query += " AND satellite_id = %s"
        params.append(satellite_id)
    if parameter:
        query += " AND parameter = %s"
        params.append(parameter)
    if start:
        query += " AND time >= %s"
        params.append(start)
    if end:
        query += " AND time <= %s"
        params.append(end)
        
    query += " ORDER BY time DESC LIMIT %s OFFSET %s"
    params.extend([limit, offset])
    
    try:
        cur.execute(query, tuple(params))
        rows = cur.fetchall()
        
        results = [
            TelemetryResponse(
                time=row[0],
                satellite_id=row[1],
                parameter=row[2],
                value=row[3],
                unit=row[4],
                status=row[5]
            ) for row in rows
        ]
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
