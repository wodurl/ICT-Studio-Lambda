def create_report(data):

    if data["recommendation"]:

        insight = f"""
        운영 인사이트

        - 최근 24시간 평균 CPU {data['avg_cpu']}%
        - 임계치 {data['threshold']}% 이하
        - ASG 용량 재검토 권장
        """

    else:

        insight = f"""
        운영 인사이트

        - 최근 24시간 평균 CPU {data['avg_cpu']}%
        - 현재 ASG 최적화 권고 없음
        """
    
    report = f"""
    AWS Budget Alert

    현재 비용 : ${data['current_cost']}
    예산 : ${data['budget']}
    예산 사용률 : {data['budget_usage']}%

    예상 월말 비용 : ${data['forecast_cost']}

    서비스별 비용

    EC2 : ${data['ec2_cost']} ({data['ec2_ratio']}%)
    EBS : ${data['ebs_cost']} ({data['ebs_ratio']}%)
    ALB : ${data['alb_cost']} ({data['alb_ratio']}%)

    ASG 현황

    Min : {data['asg_min']}
    Desired : {data['asg_desired']}
    Max : {data['asg_max']}

    최근 24시간 평균 CPU

    {data['avg_cpu']}%

    {insight}

    """
    return report