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
    AlarmName='Web_Server_LOW_CPU_Utilization',
    ComparisonOperator='LessThanOrEqualToThreshold',
    EvaluationPeriods=1,
    MetricName='CPUUtilization',
    Namespace='AWS/EC2',
    Period=300,
    Statistic='Average',
    Threshold=10.0,
    ActionsEnabled=True,
    AlarmActions=[
        f'arn:aws:swf:us-east-1:{account_id}:action/actions/AWS_EC2.InstanceId.Stop/1.0',
        f'arn:aws:sns:us-east-1:{account_id}:ScottDemoTopic'
    ],
    AlarmDescription='Alarm when server CPU is lower than 10%',
    Dimensions=[
        {
        'Name': 'InstanceId',
        'Value': instance
        },
    ]
)