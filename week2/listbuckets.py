#!/usr/bin/env python3
import boto3

# Initialize the S3 client
s3client = boto3.client('s3')

# Retrieve a list of all S3 buckets
bucket_list = s3client.list_buckets()

# Iterate through the 'Buckets' list found in the response dictionary
for bucket in bucket_list['Buckets']:
    bucket_name = bucket['Name']
    print(f"Bucket Name is: {bucket_name}")

    # Request a list of all objects inside the current bucket
    obj_response = s3client.list_objects_v2(Bucket=bucket_name)

    # Check if the bucket actually contains any items
    if 'Contents' in obj_response:
        for obj in obj_response['Contents']:
            print(f"  - Object: {obj['Key']}")
    else:
        print("  - Bucket is empty")