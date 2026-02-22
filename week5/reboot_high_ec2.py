#!/usr/bin/env python3

import boto3
import ec2
import sns

DRYRUN = False

# Initialize STS client to retrieve AWS Account ID
sts_client = boto3.client("sts")
account_id = sts_client.get_caller_identity()['Account']

# Initialize EC2 client and get the AMI ID
ec2_client = boto3.client('ec2')
image = ec2.Get_Image(ec2_client)

# Launch the instance
instance = ec2.Create_EC2(ec2_client,image)

# Initialize CloudWatch client
cw_client = boto3.client('cloudwatch')

# Setup SNS Topic and Email Subscription
topicARN = sns.CreateSNSTopic('ScottDemoTopic')
subscriptionARN = sns.SubscribeEmail(topicARN,'sjbennett2@madisoncollege.edu')


# Configure the CloudWatch Alarm
response = cw_client.put_metric_alarm(
    AlarmName='Web_Server_HIGH_CPU_Utilization',
    ComparisonOperator='GreaterThanThreshold',
    EvaluationPeriods=2,
    MetricName='CPUUtilization',
    Namespace='AWS/EC2',
    Period=300,
    Statistic='Average',
    Threshold=70.0,
    ActionsEnabled=True,
    AlarmActions=[
        f'arn:aws:automate:us-east-1:ec2:reboot',
        f'arn:aws:sns:us-east-1:{account_id}:ScottDemoTopic'
    ],
    AlarmDescription='Alarm when server CPU exceeds 70%',
    Dimensions=[
        {
        'Name': 'InstanceId',
        'Value': instance
        },
    ]
)