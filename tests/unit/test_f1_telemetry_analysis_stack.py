import aws_cdk as core
import aws_cdk.assertions as assertions

from f1_telemetry_analysis.f1_telemetry_analysis_stack import F1TelemetryAnalysisStack

# example tests. To run these tests, uncomment this file along with the example
# resource in f1_telemetry_analysis/f1_telemetry_analysis_stack.py
def test_sqs_queue_created():
    app = core.App()
    stack = F1TelemetryAnalysisStack(app, "f1-telemetry-analysis")
    template = assertions.Template.from_stack(stack)

#     template.has_resource_properties("AWS::SQS::Queue", {
#         "VisibilityTimeout": 300
#     })
