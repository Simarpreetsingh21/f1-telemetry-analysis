from aws_cdk import (
    Stack,
    Duration,
    RemovalPolicy,
    aws_kinesis as kinesis,
    aws_lambda as _lambda,
    aws_lambda_event_sources as lambda_event_sources,
    aws_dynamodb as dynamodb,
    aws_s3 as s3,
    aws_iam as iam,
    CfnOutput,
)
from constructs import Construct

class F1TelemetryAnalysisStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # 1) Ingestion: Kinesis Data Stream
        stream = kinesis.Stream(
            self, "TelemetryStream",
            stream_name=None,            
            shard_count=1,
            retention_period=Duration.hours(24)
        )

       
        raw_bucket = s3.Bucket(
            self, "RawDataBucket",
            versioned=False,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            encryption=s3.BucketEncryption.S3_MANAGED,
            removal_policy=RemovalPolicy.RETAIN, 
            auto_delete_objects=False
        )

        # 3) Processed storage: DynamoDB
        #    PK = car, SK = ts (ISO timestamp), enables "last N laps per car" queries
        table = dynamodb.Table(
            self, "TelemetryTable",
            partition_key=dynamodb.Attribute(name="car", type=dynamodb.AttributeType.STRING),
            sort_key=dynamodb.Attribute(name="ts", type=dynamodb.AttributeType.STRING),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            removal_policy=RemovalPolicy.RETAIN
        )

        # 4) Processing: Lambda (triggered by Kinesis)
        processor_fn = _lambda.Function(
            self, "TelemetryProcessorFn",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="processor.handler",
            code=_lambda.Code.from_asset("lambda"),
            timeout=Duration.seconds(60),
            memory_size=256,
            environment={
                "TABLE_NAME": table.table_name,
                "RAW_BUCKET": raw_bucket.bucket_name,
            }
        )

        table.grant_write_data(processor_fn)
        raw_bucket.grant_put(processor_fn)

        # Allow Lambda to read Kinesis batch payloads (added by event source internally),
        processor_fn.role.add_managed_policy(
            iam.ManagedPolicy.from_aws_managed_policy_name("service-role/AWSLambdaBasicExecutionRole")
        )

        # Event Source: Kinesis -> Lambda
        processor_fn.add_event_source(
            lambda_event_sources.KinesisEventSource(
                stream,
                starting_position=_lambda.StartingPosition.TRIM_HORIZON,
                batch_size=100,
                bisect_batch_on_error=True,
                retry_attempts=2,
                parallelization_factor=1,
                tumbling_window=Duration.seconds(0)
            )
        )

        # Helpful outputs for anyone who wants to deploy
        CfnOutput(self, "KinesisStreamName", value=stream.stream_name)
        CfnOutput(self, "RawBucketName", value=raw_bucket.bucket_name)
        CfnOutput(self, "DynamoTableName", value=table.table_name)
