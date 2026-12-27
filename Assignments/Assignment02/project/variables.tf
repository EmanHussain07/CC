variable "aws_region" {
  description = "AWS region for the stack"
  type        = string
}

variable "availability_zone" {
  description = "Availability Zone of the public subnet"
  type        = string
}

variable "ami_id" {
  description = "Amazon Linux 2023 x86-64 AMI ID"
  type        = string
}

variable "vpc_cidr_block" {
  description = "IPv4 CIDR block of the VPC"
  type        = string

  validation {
    condition     = can(cidrnetmask(var.vpc_cidr_block))
    error_message = "vpc_cidr_block must be a valid IPv4 CIDR."
  }
}

variable "subnet_cidr_block" {
  description = "IPv4 CIDR block of the public subnet, inside the VPC CIDR"
  type        = string

  validation {
    condition     = can(cidrnetmask(var.subnet_cidr_block))
    error_message = "subnet_cidr_block must be a valid IPv4 CIDR."
  }

  validation {
    condition = try(
      tonumber(split("/", var.subnet_cidr_block)[1]) >= tonumber(split("/", var.vpc_cidr_block)[1]) &&
      cidrhost("${cidrhost(var.subnet_cidr_block, 0)}/${split("/", var.vpc_cidr_block)[1]}", 0) == cidrhost(var.vpc_cidr_block, 0),
      false
    )
    error_message = "subnet_cidr_block must lie within vpc_cidr_block."
  }
}

variable "env_prefix" {
  description = "Unique prefix for names and tags"
  type        = string
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
}

variable "public_key" {
  description = "Path to the SSH public key file"
  type        = string
}

variable "backend_servers" {
  description = "Apache backends to create"
  type = list(object({
    name        = string
    suffix      = string
    script_path = string
  }))

  validation {
    condition = (
      length(var.backend_servers) == 3 &&
      toset([for s in var.backend_servers : s.name]) == toset(["web-1", "web-2", "web-3"])
    )
    error_message = "backend_servers must contain exactly web-1, web-2 and web-3."
  }
}
