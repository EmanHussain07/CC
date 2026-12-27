# Assignment 02: Nginx Load Balancer with Apache Backends

## Architecture

    Internet -> Internet Gateway -> VPC 10.0.0.0/16
    Public subnet 10.0.10.0/24 (ap-southeast-1a)
      nginx-proxy (80 redirect, 443 TLS, cache, rate limit)
        |--> web-1 (primary)
        |--> web-2 (primary)
        |--> web-3 (backup)

## Prerequisites
GitHub Codespace, AWS CLI, Terraform 1.9+, AWS account (ap-southeast-1), SSH key ~/.ssh/id_ed25519.

## Deployment

    cp terraform.tfvars.example terraform.tfvars
    terraform init
    terraform validate
    terraform plan -out=assignment02.tfplan
    terraform apply assignment02.tfplan

## VPC and routing
The VPC aws_vpc.myapp_vpc is in the root main.tf. Its ID and default route table ID are passed to the networking module, which creates the public subnet and Internet Gateway and adds a 0.0.0.0/0 route to the main route table used by the subnet.

## Modules
| Module | Inputs | Outputs |
|---|---|---|
| networking | vpc_id, default_route_table_id, subnet_cidr_block, availability_zone, env_prefix | vpc_id, subnet_id, igw_id, route_table_id |
| security | vpc_id, env_prefix, my_ip | nginx_sg_id, backend_sg_id |
| webserver | env_prefix, instance_name, instance_type, ami_id, availability_zone, subnet_id, security_group_id, public_key, script_path, instance_suffix, common_tags | instance_id, public_ip, private_ip |

## Security groups
| Group | SSH 22 | Web | Outbound |
|---|---|---|---|
| Nginx | Codespace IP /32 | 80, 443 from anywhere | All |
| Backends | Codespace IP /32 | 80 from Nginx group | All |

## Backend configuration
The Nginx upstream uses the backend private IPs; web-3 is the backup. scripts/task6-apply.sh adds error pages and rate limiting (5 r/s, burst 10, status 429). scripts/health-check.sh checks backends every 30 seconds.

## Tests
HTTPS, load balancing, cache MISS/HIT, backup failover, custom 404/502, HTTP 429, health ALERT and RECOVERED.

## Logs
/var/log/nginx/access.log, /var/log/nginx/error.log, ~/backend-health.log, /var/log/cloud-init-output.log

## Troubleshooting
502: check upstream IPs, security group and httpd. SSH timeout: run terraform apply again. HTTPS error: copy the certificate again.

## Limitations
The backup test shows failover when both primaries are down. The single proxy and single Availability Zone are still single points of failure.
