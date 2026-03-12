import boto3
import botocore

# This script audits all S3 buckets in the current AWS account to identify buckets that are publicly accessible.

def AuditS3Buckets():

    # Initialize the S3 client
    s3 = boto3.client('s3')
    
    print(f"{'S3 BUCKET NAME':<45} | {'SECURITY STATUS'}")
    print("-" * 70)

    try:
        # Retrieve a list of all buckets in the account
        bucketsResponse = s3.list_buckets()
        buckets = bucketsResponse.get('Buckets', [])

        if not buckets:
            print("No S3 buckets found in this account.")
            return

        # Loop through each bucket to check its policy status
        for bucket in buckets:
            bucketName = bucket['Name']
            
            try:
                # Check the policy status to see if 'IsPublic' is True
                # This function specifically returns a boolean for public status
                statusResponse = s3.get_bucket_policy_status(Bucket=bucketName)
                isPublic = statusResponse.get('PolicyStatus', {}).get('IsPublic', False)

                if isPublic:
                    # Print a friendly warning message for public buckets
                    print(f"{bucketName:<45} | [!] WARNING: PUBLIC ACCESS DETECTED")
                else:
                    # Print status for secure buckets
                    print(f"{bucketName:<45} | [+] SECURE: PRIVATE")

            except botocore.exceptions.ClientError as e:
                # Handle cases where a bucket has no policy at all or the user lacks permission to read the policy
                errorCode = e.response['Error']['Code']
                if errorCode == 'NoSuchBucketPolicy':
                    print(f"{bucketName:<45} | [+] SECURE: NO POLICY (DEFAULT PRIVATE)")
                elif errorCode == 'AccessDenied':
                    print(f"{bucketName:<45} | [?] ERROR: ACCESS DENIED (AUDIT FAILED)")
                else:
                    print(f"{bucketName:<45} | [?] ERROR: {errorCode}")

    except botocore.exceptions.ClientError as e:
        # Catch general connection or authentication errors
        print(f"A critical error occurred while listing buckets: {e}")

if __name__ == "__main__":
    AuditS3Buckets()