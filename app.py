#!/usr/bin/env python3
import os

import aws_cdk as cdk

from f1_telemetry_analysis.f1_telemetry_analysis_stack import F1TelemetryAnalysisStack


app = cdk.App()
F1TelemetryAnalysisStack(app, "F1TelemetryAnalysisStack")

app.synth()
