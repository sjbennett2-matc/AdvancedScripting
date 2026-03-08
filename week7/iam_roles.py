import boto3
import datetime
import pytz
import botocore

# Initialize the IAM client
iam = boto3.client('iam')

def AuditIamRoles():
    # Define the 90-day window using the specific logic required
    now = pytz.utc.localize(datetime.datetime.utcnow())
    ninetyDaysAgo = now - datetime.timedelta(days=90)

    try:
        # Find the function to list IAM roles
        paginator = iam.get_paginator('list_roles')
        for page in paginator.paginate():
            for role in page['Roles']:
                roleName = role['RoleName']
                createDate = role['CreateDate']

                # Check if role was created in the last 90 days
                if createDate > ninetyDaysAgo:
                    print(f"Role Name: {roleName} (Created: {createDate})")
                    # Managed Policies (Attached)
                    try:
                        managedResponse = iam.list_attached_role_policies(RoleName=roleName)
                        for policy in managedResponse.get('AttachedPolicies', []):
                            print(f"  - Managed Policy: {policy['PolicyName']}")
                    except botocore.exceptions.ClientError:
                        # Catch unauthorized exceptions and print friendly message
                        print(f"  [!] Note: Not authorized to view managed policies for {roleName}")

                    # Unmanaged Policies (Inline)
                    try:
                        inlineResponse = iam.list_role_policies(RoleName=roleName)
                        for policy_name in inlineResponse.get('PolicyNames', []):
                            print(f"  - Inline Policy:  {policy_name}")
                    except botocore.exceptions.ClientError:
                        # Catch unauthorized exceptions and print friendly message
                        print(f"  [!] Note: Not authorized to view inline policies for {roleName}")
                    print("")

    except botocore.exceptions.ClientError as e:
        print(f"A general AWS error occurred: {e}")

if __name__ == "__main__":
    AuditIamRoles()