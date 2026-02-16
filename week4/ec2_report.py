#!/usr/bin/env python3

import boto3,csv

"""
Fetches EC2 instances using a paginator to handle accounts with many instances.
Accepts dynamic filter names and values for flexibility. Returns a list.
"""
def Get_Instances(filter_name, filter_value):
    ec2client = boto3.client('ec2')
    paginator = ec2client.get_paginator('describe_instances')
    page_list = paginator.paginate(
        Filters=[
            {
            'Name': filter_name,
            'Values': [filter_value]
            },
        ]
    )
    response = []
    for page in page_list:
        for reservation in page['Reservations']:
            response.append(reservation)
    return response

"""
Writes the collected instance data to a CSV file.
newline='' is used to prevent blank rows between data entries.
"""
def CSV_Writer(header, content):
    hFile = open('export.csv', 'w', newline='')
    writer = csv.DictWriter(hFile,fieldnames=header)
    writer.writeheader()
    for line in content:
         writer.writerow(line)
    hFile.close()

# Test the function by filtering for a specific instance type
def main():
    response = Get_Instances('instance-type', 't2.micro')

    # Define the columns for the report
    headerRow = ['InstanceId', 'InstanceType', 'State', 'PublicIpAddress', 'MonitoringState', 'Name']
    content = []
    for reservation in response:
        for instance in reservation['Instances']:

            # Extract the 'Name' from the Tags list
            instance_name = "No Name Tag"
            if 'Tags' in instance:
                for tag in instance['Tags']:
                    if tag['Key'] == 'Name':
                        instance_name = tag['Value']
            # Build a dictionary for each instance to match CSV headers
            content.append(
                {
                'InstanceId': instance['InstanceId'],
                'InstanceType': instance['InstanceType'],
                'State': instance['State']['Name'],

                # Use .get() to provide a default value if PublicIpAddress is missing
                'PublicIpAddress': instance.get('PublicIpAddress', 'N/A'),

                # Accessing only the State string from the Monitoring dictionary
                'MonitoringState': instance['Monitoring']['State'],
                'Name': instance_name
                }
            )
    for row in content:
        print(row)

    # Write the data to export.csv
    CSV_Writer(headerRow, content)

if __name__ == "__main__":
    main()