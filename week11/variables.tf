# Defines a custom input variable to allow naming of the EC2 instance
variable "instance_name" {
    description = "Value of the Name tag for the EC2 instance"
    type = string
    default = "Scott-Server"
}