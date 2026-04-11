terraform {
    # Configure Terraform to use Terraform Cloud
    cloud {
        # Specify the Terraform Cloud organization name
        organization = "advanced-scripting-for-cloud-sb"
        # Define the workspace within that organization
        workspaces {
            name = "scott-demo"
        }
    }
    # Define the required providers and their versions for this project
    required_providers {
        aws = {
            source = "hashicorp/aws"
            version = "~> 3.27"
        }
    }
    # Ensure the local Terraform binary version is compatible
    required_version = ">= 0.14.9"
}

provider "aws" {
    # Choose the region
    region = "us-east-1"
}

data "aws_iam_role" "lab_role" {
    # Choose the IAM role
    name = "LabRole"
}

# Create the Lambda function
resource "aws_lambda_function" "test_lambda"{
    filename = "startEC2.zip"
    function_name = "scott_function"
    role = data.aws_iam_role.lab_role.arn
    runtime = "python3.9"
    handler = "startEC2.lambda_handler"
}