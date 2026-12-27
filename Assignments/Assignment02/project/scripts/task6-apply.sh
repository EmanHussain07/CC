#!/usr/bin/env bash
# Run on the Nginx instance with sudo, after Task 5.
set -euo pipefail
conf=/etc/nginx/nginx.conf
dir=/usr/share/nginx/errors

if grep -q limit_req_zone "$conf"; then
  echo "Task 6 settings already present"
  exit 0
fi

install -d -m 0755 "$dir"
page() {
  printf '<!doctype html>\n<html><head><meta charset="utf-8"><title>%s</title></head>\n<body style="font-family:sans-serif;text-align:center;margin-top:5rem">\n<h1>%s - %s</h1>\n<p>Assignment 02 custom error page</p>\n</body></html>\n' \
    "$1" "$1" "$2" > "$dir/$1.html"
}
page 404 "Page Not Found"
page 502 "Bad Gateway"
page 503 "Service Unavailable"

cp "$conf" "$conf.pre-task6"

sed -i '/use_temp_path=off;/a\
\
    limit_req_zone $binary_remote_addr zone=req_limit:10m rate=5r/s;\
    limit_req_status 429;' "$conf"

sed -i '/proxy_next_upstream_tries 3;/a\
\
        proxy_intercept_errors on;\
        error_page 404 /errors/404.html;\
        error_page 502 504 /errors/502.html;\
        error_page 503 /errors/503.html;\
\
        location ^~ /errors/ {\
            internal;\
            alias /usr/share/nginx/errors/;\
        }' "$conf"

sed -i '/proxy_pass http:\/\/backend_servers/a\
            limit_req zone=req_limit burst=10 nodelay;' "$conf"

if nginx -t; then
  systemctl reload nginx
else
  cp "$conf.pre-task6" "$conf"
  exit 1
fi
