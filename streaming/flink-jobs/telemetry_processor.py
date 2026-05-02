# streaming/flink-jobs/telemetry_processor.py
import os
import json
from pyflink.common import WatermarkStrategy, Configuration
from pyflink.datastream import StreamExecutionEnvironment, RuntimeExecutionMode
from pyflink.datastream.connectors.kafka import KafkaSource, KafkaSink, KafkaRecordSerializationSchema, DeliveryGuarantee
from pyflink.common.serialization import SimpleStringSchema
from pyflink.datastream.functions import MapFunction

# Validation rules (Step 6)
VALID_RANGES = {
    "battery_voltage": (0, 100),
    "cpu_temp": (-50, 150),
    "solar_panel_current": (0, 50),
    "gyro_x": (-1000, 1000),
    "gyro_y": (-1000, 1000),
    "gyro_z": (-1000, 1000)
}

class TelemetryValidator(MapFunction):
    def map(self, value):
        try:
            data = json.loads(value)
            param = data.get("parameter")
            val = data.get("value")
            ts = data.get("timestamp")
            
            # Validation logic
            if not param or val is None or ts is None:
                data["status"] = "INVALID"
                return json.dumps(data)
            
            # Range check
            if param in VALID_RANGES:
                min_v, max_v = VALID_RANGES[param]
                if not (min_v <= val <= max_v):
                    data["status"] = "INVALID"
                    return json.dumps(data)
            
            # Future timestamp check
            if ts > int(os.environ.get("CURRENT_TIME_OVERRIDE", 9999999999999)): # Mock check
                 data["status"] = "INVALID"
                 return json.dumps(data)

            # Transformation (Example: Unit normalization if needed)
            # For now, just mark as VALID
            data["status"] = "VALID"
            return json.dumps(data)
            
        except Exception:
            return json.dumps({"status": "CORRUPTED", "raw_data": value})

def run_telemetry_processor():
    env = StreamExecutionEnvironment.get_execution_environment()
    env.set_runtime_mode(RuntimeExecutionMode.STREAMING)
    
    # Kafka Config
    kafka_brokers = os.environ.get("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
    
    # Kafka Source
    source = KafkaSource.builder() \
        .set_bootstrap_servers(kafka_brokers) \
        .set_topics("telemetry.raw") \
        .set_group_id("telemetry-processor-group") \
        .set_value_only_deserializer(SimpleStringSchema()) \
        .build()

    # Kafka Sinks
    processed_sink = KafkaSink.builder() \
        .set_bootstrap_servers(kafka_brokers) \
        .set_record_serializer(
            KafkaRecordSerializationSchema.builder()
                .set_topic("telemetry.processed")
                .set_value_serialization_schema(SimpleStringSchema())
                .build()
        ) \
        .set_delivery_guarantee(DeliveryGuarantee.AT_LEAST_ONCE) \
        .build()

    dlq_sink = KafkaSink.builder() \
        .set_bootstrap_servers(kafka_brokers) \
        .set_record_serializer(
            KafkaRecordSerializationSchema.builder()
                .set_topic("telemetry.dlq")
                .set_value_serialization_schema(SimpleStringSchema())
                .build()
        ) \
        .build()

    # Processing Pipeline
    ds = env.from_source(source, WatermarkStrategy.no_watermarks(), "Kafka Source")
    
    # Map and Filter
    processed_stream = ds.map(TelemetryValidator())
    
    # Branching (Side outputs would be better, but simple filter for now)
    valid_stream = processed_stream.filter(lambda x: json.loads(x).get("status") == "VALID")
    invalid_stream = processed_stream.filter(lambda x: json.loads(x).get("status") != "VALID")
    
    valid_stream.sink_to(processed_sink)
    invalid_stream.sink_to(dlq_sink)

    env.execute("Satellite Telemetry Processor")

if __name__ == "__main__":
    run_telemetry_processor()
