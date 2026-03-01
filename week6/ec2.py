#!/usr/bin/env python3

import boto3,botocore

def Get_Image(ec2client):
    # Searches for a specific Amazon Linux 2 AMI ID based on filters
    image_response = ec2client.describe_images(
        Filters=[
            {
            'Name': 'description',
            'Values': ['Amazon Linux 2 AMI*']
            },
            {
            'Name': 'architecture',
            'Values': ['x86_64']
            },
            {
            'Name': 'owner-alias',
            'Values': ['amazon']
            }
        ]
    )
    # Returns the ImageId of the first matching result from the list
    return image_response['Images'][0]['ImageId']

def Create_EC2(ec2client, image_id):
    # Launches a new t2.micro EC2 instance using the provided AMI ID
    DRYRUN = False
    response = ec2client.run_instances(
        ImageId=image_id,
        InstanceType='t2.micro',
        MaxCount=1,
        MinCount=1,
        DryRun=DRYRUN,

        # Added a Security Group, Key & User Data for a Web Server
        SecurityGroups=['WebSG'],
        KeyName='vockey',  
        UserData='''
            #!/bin/bash -ex
            **# Updated to use Amazon Linux 2
            yum -y update
            yum -y install httpd php mysql php-mysql wget unzip
            /usr/bin/systemctl enable httpd
            /usr/bin/systemctl start httpd
            cd /var/www/html
            wget https://aws-tc-largeobjects.s3-us-west-2.amazonaws.com/CUR-TF-100-ACCLFO-2/lab6-scaling/lab-app.zip
            unzip lab-app.zip -d /var/www/html/
            chown apache:root /var/www/html/rds.conf.php
        '''
    )
    # Returns the InstanceId of the newly created instance
    return response['Instances'][0]['InstanceId']

def main():
    # Initialize the EC2 client
    client = boto3.client('ec2')

    try:
        # Look up the AMI and launch the instance
        image_id = Get_Image(client)
        instance_id = Create_EC2(client, image_id)

        # Initialize the EC2 Resource
        ec2 = boto3.resource('ec2')
        instance = ec2.Instance(instance_id)

        # Initial state check
        print(f"Before waiting: Instance is {instance.state['Name']}")

        # Wait until the instance is running and refresh the data
        instance.wait_until_running()
        instance.load()
        print(f"After waiting: Instance is {instance.state['Name']}")
        
        # Print the public IP address
        print(f"Public IP Address: {instance.public_ip_address}")

        # Print the initial tags
        print(f"Initial Tags: {instance.tags}")  

        # Use create_tags function to add a Name tag
        instance.create_tags(
            Tags=[
                {
                'Key': 'Name',
                'Value': 'Scott' 
                },
            ]
        )

        # Reload the object and print the updated tags
        instance.load() 
        print(f"Updated Tags: {instance.tags}")

        # Shut down the instance
        instance.terminate()
        print(f"Before terminated: Instance is {instance.state['Name']}")

        # Wait for the termination process to complete and load the data
        instance.wait_until_terminated()
        instance.load()
        print(f"After terminated: Instance is {instance.state['Name']}")

    # Handle service errors
    except botocore.exceptions.ClientError as error:
        code = error.response['Error']['Code']
        # Provide a specific hint if the user lacks permissions or has a region mismatch
        if code == 'UnauthorizedOperation':
            print("UnauthorizedOperation: Check your AWS region configuration.")
        else:
            # Print the standard error message for other AWS-related failures
            print(f"{error}")
    except Exception as exc:
        # catch-all; just print the exception
        print(f"{exc}")

if __name__ == "__main__":
    main()  