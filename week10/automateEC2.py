import boto3

# Initialize the EC2 client
ec2 = boto3.client('ec2')

# Finds and stops all EC2 instances tagged with 'env: dev'
def Stop_EC2():
    response = ec2.describe_instances(
        Filters=[
            {
                'Name': 'tag:env',
                'Values': ['dev']
            }
        ]
    )
    instance_list = []
    # Loop through the 'Reservations' and 'Instances' lists
    for reservation in response['Reservations']:
        for instance in reservation['Instances']:
            # Collect the unique Instance ID for each matching machine
            instance_list.append(instance['InstanceId'])
    # Send the list of IDs to stop_instances
    stop_response = ec2.stop_instances(InstanceIds=instance_list)
    return stop_response

# Finds and starts all EC2 instances tagged with 'env: dev'
def Start_EC2():
    response = ec2.describe_instances(
        Filters=[
            {
                'Name': 'tag:env',
                'Values': ['dev']
            }
        ]
    )
    instance_list = []
    # Loop through the 'Reservations' and 'Instances' lists
    for reservation in response['Reservations']:
        for instance in reservation['Instances']:
            # Collect the unique Instance ID for each matching machine
            instance_list.append(instance['InstanceId'])
    # Send the list of IDs to start_instances
    start_response = ec2.start_instances(InstanceIds=instance_list)
    return start_response

def main():
    #print(Stop_EC2())
    print(Start_EC2())

if __name__ == "__main__":
    main()
