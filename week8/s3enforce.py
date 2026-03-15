#!/usr/bin/env python3

import boto3

# Creates a bucket and returns the name of the bucket created
def CreateBucket(bucket_name):
    s3client = boto3.client('s3')
    response = s3client.create_bucket(Bucket=bucket_name)
    return response

# Deletes an existing bucket and returns the name of the bucket deleted
def DeleteBucket(bucket_name):
    s3client = boto3.client('s3')
    response = s3client.delete_bucket(Bucket=bucket_name)
    return response

# Enforces versioning on the bucket
def EnforceVersioning(bucket_name):
    s3client = boto3.client('s3')
    response = s3client.put_bucket_versioning(
        Bucket=bucket_name,
        VersioningConfiguration={
            'MFADelete': 'Disabled',
            'Status': 'Enabled',
        }
    )
    return response

# Applies a bucket policy
def SetBucketPolicy(bucket_name, policy):
    s3client = boto3.client('s3')
    response = s3client.put_bucket_policy(
        Bucket=bucket_name,
        Policy=policy
    )
    return response

def main():
    # Define the unique name for the bucket
    bucket_name = "sjbennett2-test-bucket"

    # Create the bucket and then immediately enable versioning
    CreateBucket(bucket_name)
    EnforceVersioning(bucket_name)

if __name__ == "__main__":
        main()  