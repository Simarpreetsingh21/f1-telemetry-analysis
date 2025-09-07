# F1 Telemetry Analysis with AWS CDK

This project simulates F1 car telemetry and builds a real-time data pipeline on AWS using CDK (Python).

## What it does
- Generates random car telemetry (speed, rpm, tire temp, lap time)  
- Streams data to **Kinesis**  
- **Lambda** processes and enriches the events  
- Stores raw batches in **S3** (NDJSON format)  
- Stores processed insights in **DynamoDB**

## Why this project
Telemetry and real-time analysis are core in motorsport. This project is a simplified demo showing how to build scalable ingestion + processing pipelines with Infrastructure as Code.

## Structure
- `generated_data.py` → Creates fake telemetry data  
- `processor.py` → Lambda that processes data  
- `f1_telemetry_analysis_stack.py` → CDK stack defining Kinesis, S3, DynamoDB, and Lambda

## How to try
1. Clone the repo  
2. Run `cdk synth` to check the stack  
3. Use `--to-file` option in `generated_data.py` to create local NDJSON if you don’t have AWS access  
4. If deploying to AWS: `cdk deploy`

## Example
```bash
python generated_data.py --car Car_44 --rate 2 --count 10 --to-file sample.ndjson
