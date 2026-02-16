#!/usr/bin/env python3
import boto3, json

# Initialize the S3 client
s3client = boto3.client('s3')

# Define the unique bucket name
bucket_name = 'sjbennett2-week2-spring26'

# Create the S3 bucket
bucket_response = s3client.create_bucket(Bucket=bucket_name)

# Define a Bucket Policy
bucket_policy = {
    'Version': '2012-10-17',
    'Statement': [{
        'Sid': 'AddPerm',
        'Effect': 'Allow',
        'Principal': '*',  # Allows anyone on the internet
        'Action': ['s3:GetObject'],  # Read-only permission
        'Resource': "arn:aws:s3:::%s/*" % bucket_name  # Applies to all files in the bucket
    }]
}

# Convert the dictionary policy into a JSON string for AWS
bucket_policy_string = json.dumps(bucket_policy)

# Apply the policy to the bucket
bucket_policy_response = s3client.put_bucket_policy(
    Bucket=bucket_name,
    Policy=bucket_policy_string
)

# Configure the bucket to behave like a website
put_bucket_response = s3client.put_bucket_website(
    Bucket=bucket_name,
    WebsiteConfiguration={
        'ErrorDocument': {'Key': 'error.html'}, 
        'IndexDocument': {'Suffix': 'index.html'}, 
    } 
)

# Upload index.html
indexFile = open('index.html', 'rb')
put_index_response = s3client.put_object(
    Body=indexFile, 
    Bucket=bucket_name, 
    Key='index.html', 
    ContentType='text/html'
)
indexFile.close()
print("Uploaded Index:", put_index_response['ResponseMetadata']['HTTPStatusCode'])

# Upload error.html 
errorFile = open('error.html', 'rb')
put_error_response = s3client.put_object(
    Body=errorFile, 
    Bucket=bucket_name, 
    Key='error.html', 
    ContentType='text/html'
)
errorFile.close()
print("Uploaded Error:", put_error_response['ResponseMetadata']['HTTPStatusCode'])