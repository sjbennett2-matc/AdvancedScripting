import boto3

# Initialize the IAM and Lambda clients
iam = boto3.client('iam')
lambda_client = boto3.client('lambda')

def Create_Lambda(function_name):
    # Retrieve the ARN for the existing IAM role
    role_response = iam.get_role(RoleName='LabRole')

    # Open the local zip file containing the deployment package in rb mode
    handler = open('lambda_start_function.zip', 'rb')
    zipped_code = handler.read()
    response = lambda_client.create_function(
        FunctionName = function_name,
        Role = role_response['Role']['Arn'],
        Publish = True,
        PackageType = 'Zip',
        Runtime = 'python3.9',
        Code = {
            'ZipFile': zipped_code
        },
        # Defines the file name and the function name inside that file to execute
        Handler = 'lambda_start_function.lambda_handler'
    )

def Invoke_Lambda(function_name):
    # Trigger the execution of the specified Lambda function
    invoke_response = lambda_client.invoke(FunctionName=function_name)
    return invoke_response

def main():
    functionName = 'startEC2'
    try:
        # Check if the function already exists
        function = lambda_client.get_function(FunctionName=functionName)
        print("Function already exists")
    except:
        # If it does not exist, proceed to create the function
        print("Creating Function")
        response = Create_Lambda(functionName)

    # Execute the function after ensuring it exists
    print("Invoking Lambda Function")
    Invoke_Lambda(functionName)

if __name__ == "__main__":
    main()