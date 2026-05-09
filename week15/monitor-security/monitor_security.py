import boto3

def monitor_security_groups():
    ec2 = boto3.client('ec2')
    
    # List all EC2 instances
    print("Fetching all EC2 instances...")
    response = ec2.describe_instances()
    
    # Nested loops to reach each Security Group of every Instance
    for reservation in response['Reservations']:
        for instance in reservation['Instances']:
            instance_id = instance['InstanceId']
            print(f"\nChecking Instance: {instance_id}")
            
            # Get security groups for the instance
            security_groups = instance.get('SecurityGroups', [])
            
            for sg in security_groups:
                sg_id = sg['GroupId']
                sg_name = sg['GroupName']
                print(f"Scanning Security Group: {sg_name} ({sg_id})")
                
                # Get detailed rules for this specific Security Group
                sg_details = ec2.describe_security_groups(GroupIds=[sg_id])['SecurityGroups'][0]

                print("Current Rules:")
                all_permissions = sg_details.get('IpPermissions', [])
                if not all_permissions:
                    print("No rules found")
                
                for rule in all_permissions:
                    proto = rule.get('IpProtocol', 'all')
                    from_p = rule.get('FromPort', 'All')
                    to_p = rule.get('ToPort', 'All')

                    # Collect all CIDR ranges for this rule
                    sources = [ip['CidrIp'] for ip in rule.get('IpRanges', [])]
                    print(f"Protocol: {proto}, Port Range: {from_p}-{to_p}, Sources: {sources}")

                ssh_open_to_all = False
                port_22_found = False
                
                # Check ingress rules
                for permission in sg_details.get('IpPermissions', []):
                    # Check if the rule involves Port 22
                    from_port = permission.get('FromPort')
                    to_port = permission.get('ToPort')
                    
                    if from_port <= 22 <= to_port:
                        port_22_found = True
                        for ip_range in permission.get('IpRanges', []):
                            cidr = ip_range.get('CidrIp')
                            
                            # Identify if open to the internet (0.0.0.0/0)
                            if cidr == '0.0.0.0/0':
                                ssh_open_to_all = True
                                print(f"Port 22 is open to the internet on {sg_name}!")
                                
                                # Revoke the rule
                                try:
                                    ec2.revoke_security_group_ingress(
                                        GroupId=sg_id,
                                        IpPermissions=[{
                                            'IpProtocol': permission['IpProtocol'],
                                            'FromPort': from_port,
                                            'ToPort': to_port,
                                            'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
                                        }]
                                    )
                                    print(f"Ingress rule 0.0.0.0/0 revoked for {sg_name}.")
                                    any_action_taken = True
                                except Exception as e:
                                    print(f"Error: Could not revoke rule: {e}")
                            else:
                                print(f"Port 22 is restricted to specific IP: {cidr}. No action needed.")
                if not port_22_found:
                    print(f"Port 22 is NOT open in this Security Group.")
                elif port_22_found and not ssh_open_to_all:
                    print(f"Port 22 is open but secure (restricted source).")

if __name__ == "__main__":
    monitor_security_groups()