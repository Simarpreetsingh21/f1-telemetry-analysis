import argparse
import json
import random
import time
import boto3
from datetime import datetime, timezone
from pathlib import Path


def iso_now():
    return datetime.now(timezone.utc).isoformat()

def generated_record(car_id: str):
    return {
        "car": car_id,
        "ts": iso_now(),
        "speed": round(random.uniform(120, 340), 1),
        "rpm": round(random.uniform(8000, 15000), 0),
        "tire_temp": round(random.uniform(70, 130), 1),
        "lap_time": round(random.uniform(75, 100), 3)
    }

def main():
    parser = argparse.ArgumentParser(description="F1 Telemetry generator")
    parser.add_argument("--car", default="Car_44")
    parser.add_argument("--rate", type=float, default=2.0, help="messages per second")
    parser.add_argument("--count", type=int, default=20)
    parser.add_argument("--stream-name", default=None, help="Kinesis stream name")
    parser.add_argument("--to-file", default=None, help="Write NDJSON to a local file instead of Kinesis")
    args = parser.parse_args()

    period = 1.0 / max(args.rate, 0.01)

    if args.to_file:
        out = Path(args.to_file)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("ab") as f:
            for _ in range(args.count):
                rec = generated_record(args.car)
                line = (json.dumps(rec, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8")
                f.write(line)
                time.sleep(period)
        print(f"Wrote {args.count} records to {out}")
        return

    if not boto3:
        print("boto3 not installed; use --to-file to generate local NDJSON.")
        return

    if not args.stream_name:
        print("Provide --stream-name to send to Kinesis, or use --to-file for local demo.")
        return

    kinesis = boto3.client("kinesis")
    for _ in range(args.count):
        rec = generated_record(args.car)
        kinesis.put_record(
            StreamName=args.stream_name,
            Data=json.dumps(rec).encode("utf-8"),
            PartitionKey=args.car
        )
        time.sleep(period)

    print(f"Sent {args.count} records to Kinesis stream '{args.stream_name}'.")

if __name__ == "__main__":
    main()
