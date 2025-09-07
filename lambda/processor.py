import base64
import json
import os
import uuid
from datetime import datetime, timezone

import boto3

dynamodb = boto3.resource("dynamodb")
s3 = boto3.client("s3")

TABLE_NAME = os.environ["TABLE_NAME"]
RAW_BUCKET = os.environ["RAW_BUCKET"]
table = dynamodb.Table(TABLE_NAME)

def _iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()

def handler(event, context):
    """
    Triggered by Kinesis.
    - Writes raw batch to S3 as NDJSON (one JSON per line)
    - Writes processed/enriched items to DynamoDB
    """
    raw_lines = []
    writes = 0

    for record in event.get("Records", []):
        # Kinesis payload is base64-encoded bytes
        payload_bytes = base64.b64decode(record["kinesis"]["data"])
        try:
            data = json.loads(payload_bytes.decode("utf-8"))
        except Exception:
            # skip malformed message
            continue

        # Keep a copy for raw S3
        raw_lines.append(json.dumps(data, separators=(",", ":"), ensure_ascii=False))

        # Basic enrichment
        # Ensure a timestamp field; use incoming ts if present else now
        ts = data.get("ts") or _iso_now()
        car = str(data.get("car", "UNKNOWN"))
        speed = float(data.get("speed", 0))
        rpm = float(data.get("rpm", 0))
        tire_temp = float(data.get("tire_temp", 0))
        lap_time = float(data.get("lap_time", 0))

        enriched = {
            "car": car,
            "ts": ts,                      # sort key
            "speed": speed,
            "rpm": rpm,
            "tire_temp": tire_temp,
            "lap_time": lap_time,
            # Derived signals
            "high_temp": tire_temp >= 110.0,
            "redline": rpm >= 14500.0,
        }

        table.put_item(Item=enriched)
        writes += 1

    # Write the whole raw batch to S3 as a single object (newline-delimited JSON)
    if raw_lines:
        key = f"raw/date={datetime.utcnow().date().isoformat()}/batch-{uuid.uuid4().hex}.ndjson"
        body = "\n".join(raw_lines).encode("utf-8")
        s3.put_object(Bucket=RAW_BUCKET, Key=key, Body=body, ContentType="application/x-ndjson")

    return {
        "statusCode": 200,
        "body": json.dumps({"processed": writes})
    }
