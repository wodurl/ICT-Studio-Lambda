from aws_api import (
    get_ec2_status,
    get_asg_status,
    get_overall_cpu,
)

from cost_budget_api import (
    get_total_cost,
    get_forecast_cost,
    get_service_costs,
    get_budget_info
)

from report import create_report
from mail import send_email
import os

CPU_THRESHOLD = float(
    os.environ["CPU_THRESHOLD"]
)

EMAIL_SUBJECT = os.environ[
    "EMAIL_SUBJECT"
]

def lambda_handler(event, context):

    running, stopped, instance_ids = (
        get_ec2_status()
    )

    avg_cpu = get_overall_cpu(
        instance_ids
    )

    asg_list = get_asg_status()

    total_cost = get_total_cost()

    budget_limit = get_budget_info()

    budget_usage = round(
        (total_cost / budget_limit) * 100,
        2)

    forecast_cost = get_forecast_cost()

    service_costs = get_service_costs()

    if total_cost > 0:

        ec2_ratio = round(
            service_costs["EC2"]
            / total_cost * 100,
            1
        )

        ebs_ratio = round(
            service_costs["EBS"]
            / total_cost * 100,
            1
        )

        alb_ratio = round(
            service_costs["ALB"]
            / total_cost * 100,
            1
        )

    else:

        ec2_ratio = 0
        ebs_ratio = 0
        alb_ratio = 0

    recommendation = (
        avg_cpu <= CPU_THRESHOLD
    )

    report_data = {

        "budget": budget_limit,

        "budget_usage": budget_usage,

        "current_cost": total_cost,

        "forecast_cost": forecast_cost,

        "ec2_cost": round(
            service_costs["EC2"], 2
        ),

        "ebs_cost": round(
            service_costs["EBS"], 2
        ),

        "alb_cost": round(
            service_costs["ALB"], 2
        ),

        "ec2_ratio": ec2_ratio,

        "ebs_ratio": ebs_ratio,

        "alb_ratio": alb_ratio,

        "avg_cpu": avg_cpu,

        "recommendation":
            recommendation,

        "threshold":
            CPU_THRESHOLD,

        "asg_min":
            asg_list[0]["min"],

        "asg_desired":
            asg_list[0]["desired"],

        "asg_max":
            asg_list[0]["max"],
    }

    report = create_report(
        report_data
    )

    print(report)

    send_email(
        EMAIL_SUBJECT,
        report
    )

    return {
        "statusCode": 200
    }