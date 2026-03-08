import boto3
import argparse
import botocore

def AuditSecurityGroups():
    # Setup argparse for security group name input
    parser = argparse.ArgumentParser(description="Audit EC2 Security Groups for 'Too Open' rules.")
    parser.add_argument('-s', '--security-group', help="Specific Security Group Name to audit")
    args = parser.parse_args()

    # Initialize the EC2 client
    ec2 = boto3.client('ec2')

    try:
        # Determine if filter by name or list all
        if args.security_group:
            # Filter by Group Name
            response = ec2.describe_security_groups(
                Filters=[{'Name': 'group-name', 'Values': [args.security_group]}]
            )
        else:
            response = ec2.describe_security_groups()

        security_groups = response.get('SecurityGroups', [])

        if not security_groups:
            print(f"No security groups found matching: {args.security_group if args.security_group else 'All'}")
            return

        for sg in security_groups:
            name = sg.get('GroupName')
            print(f"\nAUDITING GROUP: {name}")
            print("-" * 40)
            # Permissions for inbound rules
            permissions = sg.get('IpPermissions', [])        
            if not permissions:
                print("  No inbound rules configured.")
                continue
            for rule in permissions:
                # Handle Port Ranges
                from_port = rule.get('FromPort', 'All')
                to_port = rule.get('ToPort', 'All')
                protocol = rule.get('IpProtocol')
                # Find IP Ranges allowed (CIDR)
                ipRanges = rule.get('IpRanges', [])                
                for ipRange in ipRanges:
                    cidr = ipRange.get('CidrIp')                  
                    # Check if CIDR is 0.0.0.0/0
                    if cidr == '0.0.0.0/0':
                        print(f"  [!] CIDR: {cidr} | Port: {from_port}-{to_port} | Protocol: {protocol}")
                        print("      WARNING: Open to the public internet!")
                    # Check if CIDR is not 0.0.0.0/0
                    else:
                        print(f"  [+] CIDR: {cidr} | Port: {from_port}-{to_port} | Protocol: {protocol}")

    except botocore.exceptions.ClientError as e:
        print(f"An AWS error occurred: {e}")

if __name__ == "__main__":
    AuditSecurityGroups()