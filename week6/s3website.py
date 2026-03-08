#!/usr/bin/env python3
import boto3,json,random,argparse,string,botocore

# Initialize the S3 client
client = boto3.client('s3')

# Define the unique bucket name
bucket_name = 'sjbennett2-week2-spring26'

# Setup argument parser to accept a custom site name from the command line
parser = argparse.ArgumentParser(description="Arguments to supply bucket name for our S3Website")
parser.add_argument('-s', '--sitename', dest='site_name', default='', type=str, help='Enter a unique bucket name for your S3 Website')

# Parse the arguments provided by the user
args = parser.parse_args()

# If no site name is provided, generate a random 10 character random string to append to the end
if not args.site_name:
    print(f"No site name was provided, we will use a random generator")
    bucket_name += "".join(random.choices(string.ascii_lowercase,k=10))
else:
    print(f"You specified a bucket name of {args.site_name}.")
    bucket_name = args.site_name

try:
    # Attempt to create the S3 bucket in the configured AWS region
    bucket_response = client.create_bucket(Bucket=bucket_name)

    # Define a Bucket Policy
    bucket_policy = {
        'Version': '2012-10-17',
        'Statement': [{
            'Sid': 'AddPerm',
            'Effect': 'Allow',
            'Principal': '*',  
            'Action': ['s3:GetObject'],  
            'Resource': "arn:aws:s3:::%s/*" % bucket_name 
        }]
    }

    # Convert the dictionary policy into a JSON string for AWS
    bucket_policy_string = json.dumps(bucket_policy)

    # Remove the 'Block Public Access' settings to allow the public policy to function
    client.delete_public_access_block(Bucket=bucket_name)

    # Apply the policy to the bucket
    bucket_policy_response = client.put_bucket_policy(
        Bucket=bucket_name,
        Policy=bucket_policy_string
    )

    # Configure the bucket to behave like a website
    put_bucket_response = client.put_bucket_website(
        Bucket=bucket_name,
        WebsiteConfiguration={
            'ErrorDocument': {'Key': 'error.html'}, 
            'IndexDocument': {'Suffix': 'index.html'}, 
        } 
    )

    # Upload index.html
    indexFile = open('index.html', 'rb')
    put_index_response = client.put_object(
        Body=indexFile, 
        Bucket=bucket_name, 
        Key='index.html', 
        ContentType='text/html'
    )
    indexFile.close()
    print("Uploaded Index:", put_index_response['ResponseMetadata']['HTTPStatusCode'])

    # Upload error.html 
    errorFile = open('error.html', 'rb')
    put_error_response = client.put_object(
        Body=errorFile, 
        Bucket=bucket_name, 
        Key='error.html', 
        ContentType='text/html'
    )
    errorFile.close()
    print("Uploaded Error:", put_error_response['ResponseMetadata']['HTTPStatusCode'])

# Catch specific error if the bucket name is already taken by another user
except client.exceptions.BucketAlreadyExists:
    print(f"Bucket {bucket_name} already exists! Please choose a different name.")
    print("Re-run the script with a valid bucket name.")

# Catch general client errors
except botocore.exceptions.ClientError as error:
    code = error.response['Error']['Code']
    # Specific check for expired or invalid AWS session tokens
    if code == 'InvalidToken':
        print("Please update your AWS credentials with a valid token")
    else:
        print(f"Some other error occurred {error}")