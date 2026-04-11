import boto3
import json

# Define the AWS region
region = 'us-east-1'

# Create the client
ec2 = boto3.client('ec2', region_name=region)

# Define the Lambda function
def lambda_handler(event, context):
    response = ec2.describe_instances(
        # Only match instances that are stopped
        Filters=[
            {
            'Name': 'instance-state-name',
            'Values': [
                'stopped',
            ]
            },
        ],
    )
    # Initialize an empty list to store the IDs of the instances
    listofinstanceids = []
    for reservation in response["Reservations"]:
        instances = reservation["Instances"]
        for instance in instances:
            print(instance["InstanceId"])
            # Add the InstanceId to the list
            listofinstanceids.append(instance["InstanceId"])
    # The default response variable
    start_response = "Nothing needed to be started"
    # Check to see if any stopped instances were found
    if len(listofinstanceids) != 0:
        start_response = ec2.start_instances(InstanceIds=listofinstanceids,DryRun=False)
    print(start_response)
    return {
        'statusCode': 200,
        'body': json.dumps(start_response)
    }