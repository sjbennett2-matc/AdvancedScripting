#!/usr/bin/env python3

import boto3
import s3enforce
import json

# Creates a new CloudTrail or starts logging if the trail already exists.
def CreateTrail(trail_name, bucket_name):
    trailClient = boto3.client('cloudtrail')
    try:
        # Attempt to create the trail and link it to the specified bucket
        response = trailClient.create_trail(S3BucketName=bucket_name, Name=trail_name)
        return response
    except trailClient.exceptions.TrailAlreadyExistsException as error:
        # If the trail was already created, start logging
        response = trailClient.start_logging(Name=trail_name)
        return response

# Function to start logging for a specified trail. 
def StartLogging(trail_name):
    trailClient = boto3.client('cloudtrail')
    response = trailClient.start_logging(Name=trail_name)
    return response

# Function to stop logging for a specified trail.
def StopLogging(trail_name):
    trailClient = boto3.client('cloudtrail')
    response = trailClient.stop_logging(Name=trail_name)
    return response

# Function to retrieve and return the logging status of a specified trail.
def GetTrailStatus(trail_name):
    trailClient = boto3.client('cloudtrail')
    try:
        response = trailClient.get_trail_status(Name=trail_name)
        return response['IsLogging']
    # Catch specific known failure (trail doesn't exist).
    except trailClient.exceptions.TrailNotFoundException as error:
        print("That trail name does not exist")
        raise NameError("That CloudTrail Trail was not found")
    # Generic catch-all for any other unexpected error.
    except:
        print("Some other error occurred")

def main():
    # Initialize STS client to retrieve AWS Account ID
    sts_client = boto3.client("sts")
    account_id = sts_client.get_caller_identity()['Account']

    # Define variable names
    bucket_name = "sjbennett2-cloudtrail-test"
    trail_name = "sjbennett2-cloudtrail-test"

    # Create the bucket and enforce versioning
    s3enforce.CreateBucket(bucket_name)
    s3enforce.EnforceVersioning(bucket_name)

    # Define the bucket policy
    policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Sid": "AWSCloudTrailAclCheck20150319",
                "Effect": "Allow",
                "Principal": {"Service": "cloudtrail.amazonaws.com"},
                "Action": "s3:GetBucketAcl",
                "Resource": f"arn:aws:s3:::{bucket_name}"
            },
            {
                "Sid": "AWSCloudTrailWrite20150319",
                "Effect": "Allow",
                "Principal": {"Service": "cloudtrail.amazonaws.com"},
                "Action": "s3:PutObject",
                "Resource": f"arn:aws:s3:::{bucket_name}/AWSLogs/{account_id}/*",
                "Condition": {"StringEquals": {"s3:x-amz-acl": "bucket-owner-full-control"}}
            }
        ]
    }
    # Apply the policy to the bucket
    s3enforce.SetBucketPolicy(bucket_name, json.dumps(policy))

    # Create the CloudTrail and link it to the bucket
    CreateTrail(trail_name, bucket_name)

    # Test enforcement: Stop logging for the trail.
    StopLogging(trail_name)
    if GetTrailStatus(trail_name):
        print("Trail is logging as expected")
    else:
        print("Trail is NOT logging, something is wrong")

if __name__ == "__main__":
    main() 