import boto3
from datetime import date, timedelta
import os

ce = boto3.client("ce")
budgets = boto3.client("budgets")


def get_total_cost():

    end_date = date.today()
    start_date = end_date.replace(day=1)

    response = ce.get_cost_and_usage(
        TimePeriod={
            "Start": str(start_date),
            "End": str(end_date),
        },
        Granularity="MONTHLY",
        Metrics=["UnblendedCost"],
        Filter={
            "Not": {
                "Dimensions": {
                    "Key": "RECORD_TYPE",
                    "Values": ["Credit"]
                }
            }
        }
    )

    amount = response["ResultsByTime"][0]["Total"][
        "UnblendedCost"
    ]["Amount"]

    print(response)

    return round(float(amount), 2)


def get_forecast_cost():

    start_date = date.today()
    end_date = start_date + timedelta(days=30)

    response = ce.get_cost_forecast(
        TimePeriod={
            "Start": str(start_date),
            "End": str(end_date),
        },
        Granularity="MONTHLY",
        Metric="UNBLENDED_COST",
    )

    amount = response[
        "Total"
    ]["Amount"]

    return round(float(amount), 2)


def get_service_costs():

    end_date = date.today()
    start_date = end_date.replace(day=1)

    response = ce.get_cost_and_usage(
        TimePeriod={
            "Start": str(start_date),
            "End": str(end_date),
        },
        Granularity="MONTHLY",
        Metrics=["UnblendedCost"],
        GroupBy=[
            {
                "Type": "DIMENSION",
                "Key": "SERVICE",
            }
        ],
        Filter={
            "Not": {
                "Dimensions": {
                    "Key": "RECORD_TYPE",
                    "Values": ["Credit"]
                }
            }
        }
    )

    result = {
        "EC2": 0,
        "EBS": 0,
        "ALB": 0,
    }

    for group in response["ResultsByTime"][0]["Groups"]:

        service = group["Keys"][0]

        cost = float(
            group["Metrics"][
                "UnblendedCost"
            ]["Amount"]
        )

        if (
            "Elastic Compute Cloud" in service
            or service == "EC2 - Other"
        ):
            result["EC2"] += cost

        elif "Elastic Block Store" in service:
            result["EBS"] += cost

        elif "Elastic Load Balancing" in service:
            result["ALB"] += cost

        print(group["Keys"][0])

    return result

def get_budget_info():

    account_id = boto3.client(
        "sts"
    ).get_caller_identity()["Account"]

    budget_name = os.environ["BUDGET_NAME"]

    response = budgets.describe_budget(
        AccountId=account_id,
        BudgetName=budget_name,
    )

    budget = response["Budget"]

    budget_limit = float(
        budget["BudgetLimit"]["Amount"]
    )

    return budget_limit