import json
from pathlib import Path
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Image, KeepTogether, Paragraph, Preformatted, SimpleDocTemplate

root = Path(__file__).resolve().parents[2]
saved = Path.home() / ".a2details.json"
if saved.exists():
    d = json.loads(saved.read_text())
else:
    d = {k: input(k + ": ") for k in ("Full name", "Registration number", "Course and section")}
    saved.write_text(json.dumps(d))
d["GitHub username"] = "EmanHussain07"
d["Assignment folder"] = "https://github.com/EmanHussain07/CC/tree/main/Assignments/Assignment02"

SHOTS = """part1_project_structure:Project structure,part1_gitignore:Git ignore rules,part1_variables_tf:Variables and validation,part1_terraform_tfvars:Regional and instance settings,part1_networking_module_main:Subnet and gateway and default route,part1_networking_module_outputs:Networking outputs,part1_security_module:Security groups,part1_security_groups_console:Deployed inbound rules,part1_locals_tf:Locals
part2_webserver_module_variables:Module inputs,part2_webserver_module_main:EC2 instance and key pair,part2_webserver_module_outputs:Module outputs,part2_main_tf_modules:Module calls
part3_apache_script:Apache User Data,part3_backend_webpage:Backend page,part3_nginx_script:Nginx User Data,part3_nginx_default_page:Nginx health response
part4_ssh_keygen:SSH key,part4_terraform_init:terraform init,part4_terraform_validate:terraform validate,part4_terraform_plan:terraform plan,part4_terraform_apply:terraform apply,part4_terraform_output:Outputs,part4_outputs_json:Outputs JSON,part4_aws_vpc:VPC,part4_aws_subnet:Subnet and route table,part4_aws_security_groups:Security groups,part4_aws_instances:Four instances
part5_ssh_nginx:SSH to Nginx,part5_nginx_conf_updated:Private upstream addresses,part5_nginx_test:Configuration test,part5_nginx_restart:Nginx active,part5_ssl_warning:Verified HTTPS,part5_web1_response:web-1 response,part5_web2_response:web-2 response,part5_load_balancing_demo:Load balancing,part5_cache_miss:Cache MISS,part5_cache_hit:Cache HIT,part5_cache_directory:Cache directory,part5_access_log_cache:Cache status in log,part5_web1_stopped:web-1 stopped,part5_web2_stopped:web-2 stopped,part5_backup_activated:Backup web-3 serving,part5_nginx_error_log:Upstream failures,part5_services_restored:Services restored,part5_ssl_certificate:Certificate and IP SAN,part5_security_headers:Security headers and timing,part5_http_redirect:HTTP redirect,part5_error_log_analysis:Error log,part5_access_log_analysis:Access log
task6_custom_404:Custom 404,task6_custom_502:Custom 502,task6_rate_limit_config:Rate limit configuration,task6_rate_limit_test:HTTP 429,task6_health_check_script:Health check script,task6_health_log:Failure and recovery log
part6_readme:Project README,part6_terraform_destroy_prompt:Destroy prompt,part6_terraform_destroy_complete:Destroy complete,part6_aws_instances_destroyed:Instances removed,part6_empty_state:Empty state"""

s = getSampleStyleSheet()
story = [Paragraph("Cloud Computing Assignment 02", s["Title"])]
story += [Paragraph(f"<b>{k}:</b> {v}", s["Normal"]) for k, v in d.items()]
story += [Paragraph("Architecture", s["Heading2"]), Preformatted("""Internet -> Internet Gateway -> VPC 10.0.0.0/16, subnet 10.0.10.0/24
  nginx-proxy (TLS, cache, rate limit)
    -> web-1, web-2 (primary)
    -> web-3 (backup)""", s["Code"])]
notes = [("Deployment notes", "Terraform init, fmt, validate, plan and apply from the Codespace. Backend private IPs were then set in the Nginx upstream."),
         ("Test results", "Requests alternated between web-1 and web-2. web-3 served when both primaries were stopped. A repeated URL went from MISS to HIT. Custom error pages, HTTP 429 and health monitoring were tested."),
         ("Troubleshooting", "After the 502 test the backends were still stopped, so the health monitor reported all three down. Starting httpd on each backend restored them."),
         ("Cleanup", "The Codespaces free limit ran out, so the resources were imported into Terraform state on Git Bash and removed with terraform destroy, then verified with an empty state and the EC2 check.")]
for title, text in notes:
    story += [Paragraph(title, s["Heading2"]), Paragraph(text, s["Normal"])]
missing = []
for task, line in enumerate(SHOTS.splitlines(), 1):
    story.append(Paragraph(f"Task {task}", s["Heading1"]))
    for item in line.split(","):
        key, caption = item.split(":")
        name = ("" if key.startswith("task6") else "assignment_") + key + ".png"
        path = root / "screenshots" / name
        if not path.exists():
            missing.append(name)
            continue
        w, h = ImageReader(str(path)).getSize()
        k = min(450 / w, 600 / h)
        story.append(KeepTogether([Image(str(path), w * k, h * k), Paragraph(f"<i>{caption}</i><br/><br/>", s["Normal"])]))
story += [Paragraph("References", s["Heading1"]), Paragraph("AWS documentation (VPC, security groups, IMDSv2); HashiCorp Terraform documentation; nginx.org documentation; curl SSL certificate documentation; course handout.", s["Normal"])]
SimpleDocTemplate(str(root / "Assignment02_Solution.pdf")).build(story)
print("PDF built. Missing:", len(missing))
print("\n".join(missing))
