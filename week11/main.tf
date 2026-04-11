terraform {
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
    # Choose the profile
    profile = "default"
    # Choose the region
    region = "us-east-1"
}

resource "aws_instance" "app_server" {
    # AMI ID for the instance
    ami = "ami-0ec10929233384c7f"
    # Specify the instance type
    instance_type = "t2.micro"
    # Specify the existing SSH key pair provided by the Lab environment
    key_name = "vockey"
    # Associate the instance with the security group defined below
    vpc_security_group_ids = [aws_security_group.web-sg.id]
    tags = {
        # Set the Name tag using a variable for identification in the AWS console
        Name = var.instance_name
    }
}

resource "aws_security_group" "web-sg" {
    name = "web-sg"
    # Inbound rule: Allow SSH traffic from anywhere
    ingress {
        from_port = 22
        to_port = 22
        protocol = "tcp"
        cidr_blocks = ["0.0.0.0/0"]
    }
    # Inbound rule: Allow HTTP traffic from anywhere
    ingress {
        from_port = 80
        to_port = 80
        protocol = "tcp"
        cidr_blocks = ["0.0.0.0/0"]
    }
    # Outbound rule: Allow the instance to communicate with the internet
    egress {
        from_port = 0
        to_port = 0
        protocol = "-1"
        cidr_blocks = ["0.0.0.0/0"]
    }
}
