terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}
provider "aws" {
  region = var.region
}
data "aws_availability_zones" "available" {
  state = "available"
}
data "aws_ami" "amazon_linux_2" {
  most_recent = true
  owners      = ["amazon"]
  filter {
    name   = "name"
    values = ["amzn2-ami-hvm-*-x86_64-gp2"]
  }
}

module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "5.0.0"

  name = "my-vpc"
  cidr = "10.0.0.0/16"

  azs             = data.aws_availability_zones.available.names
  private_subnets = var.private_subnets
  public_subnets  = var.public_subnets

  map_public_ip_on_launch = true
  enable_nat_gateway      = false
  enable_vpn_gateway      = false
}

module "web-sg" {
  source  = "terraform-aws-modules/security-group/aws//modules/http-80"
  version = "5.0.0"

  name        = "web-sg"
  vpc_id      = module.vpc.vpc_id
  ingress_cidr_blocks = ["0.0.0.0/0"]
}

module "ec2_instance" {
  source  = "terraform-aws-modules/ec2-instance/aws"
  version = "5.0.0"

  name = "Scott-web-server"

  ami                    = data.aws_ami.amazon_linux_2.id
  instance_type          = "t2.micro"
  key_name               = "vockey"
  monitoring             = true
  vpc_security_group_ids = [module.web-sg.security_group_id]
  subnet_id              = module.vpc.public_subnets[0]

  user_data = templatefile("${path.module}/init-script.sh", {
    file_content = "Scott Bennett"
  })
}

output "web_server_public_ip" {
  value = module.ec2_instance.public_ip
}