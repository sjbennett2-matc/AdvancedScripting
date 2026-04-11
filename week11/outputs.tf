# Outputs the assigned ID for the created EC2 instance
output "instance_id" {
    description = "ID of the EC2 instance"
    value = aws_instance.app_server.id
}
# Outputs the public IPv4 address assigned to the EC2 instance
output "instance_public_ip" {
    description = "Public IP address of the EC2 instance"
    value = aws_instance.app_server.public_ip
}