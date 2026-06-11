import boto3
from datetime import datetime, timedelta

# AWS 서비스 클라이언트 생성

ec2 = boto3.client("ec2")
asg = boto3.client("autoscaling")
cloudwatch = boto3.client("cloudwatch")

def get_ec2_status():
    """
    EC2 인스턴스 상태 조회

    Returns:
        running (int): 실행 중인 인스턴스 수
        stopped (int): 중지된 인스턴스 수
        instance_ids (list): CPU 조회를 위한 인스턴스 ID 목록
    """

    running = 0
    stopped = 0

    reservations = ec2.describe_instances()["Reservations"]

    instance_ids = []

    for reservation in reservations:
        for instance in reservation["Instances"]:

            instance_id = instance["InstanceId"]
            instance_ids.append(instance_id)

            state = instance["State"]["Name"]

            if state == "running":
                running += 1

            elif state == "stopped":
                stopped += 1

    return running, stopped, instance_ids


def get_asg_status():
    """
    Auto Scaling Group 설정 조회

    Returns:
        [
            {
                name,
                min,
                desired,
                max
            }
        ]
    """

    groups = asg.describe_auto_scaling_groups()["AutoScalingGroups"]

    result = []

    for group in groups:

        result.append(
            {
                "name": group["AutoScalingGroupName"],
                "min": group["MinSize"],
                "desired": group["DesiredCapacity"],
                "max": group["MaxSize"],
            }
        )

    return result


def get_average_cpu(instance_id):
    """
    CloudWatch에서 최근 1일 평균 CPU 사용률 조회


    Args:
        instance_id (str)

    Returns:
        float : 평균 CPU 사용률
    """

    end_time = datetime.utcnow()
    start_time = end_time - timedelta(days=1)

    response = cloudwatch.get_metric_statistics(
        Namespace="AWS/EC2",
        MetricName="CPUUtilization",
        Dimensions=[
            {
                "Name": "InstanceId",
                "Value": instance_id,
            }
        ],
        StartTime=start_time,
        EndTime=end_time,
        Period=3600,  # 1일 단위
        Statistics=["Average"],
    )

    datapoints = response["Datapoints"]

    if not datapoints:
        return 0

    avg = sum(x["Average"] for x in datapoints) / len(datapoints)

    return round(avg, 2)

def get_overall_cpu(instance_ids):

    cpu_results = []

    for instance_id in instance_ids:

        cpu_results.append(
            get_average_cpu(instance_id)
        )

    if not cpu_results:
        return 0

    return round(
        sum(cpu_results) / len(cpu_results),
        2
    )