import json
import boto3

def Start_EC2():
    # Initialize the EC2 client
    ec2 = boto3.client('ec2')
    response = ec2.describe_instances()
    instance_list = []
    # Loop through the 'Reservations' and 'Instances' lists
    for reservation in response['Reservations']:
        for instance in reservation['Instances']:
            # Collect the unique Instance ID for each matching machine
            instance_list.append(instance['InstanceId'])
    # Send the list of IDs to start_instances
    start_response = ec2.start_instances(InstanceIds=instance_list)
    return start_response

def lambda_handler(event, context):
    # TODO implement
    # Call the helper function to stop the EC2 instances
    response = Start_EC2()
    # Loop through the 'StartingInstances' list
    for instance in response['StartingInstances']: 
        # Print each Instance ID to the CloudWatch logs
        print(instance['InstanceId'])
    return {
        'statusCode': 200,
        'body': json.dumps('Hello from Lambda!')
    }