#!/usr/bin/env bash
# Usage: ./health-check.sh web-1=IP web-2=IP web-3=IP
# Checks every backend over HTTP every 30 seconds. Stop with Ctrl+C.
set -uo pipefail

LOG_FILE=${LOG_FILE:-$HOME/backend-health.log}
INTERVAL=${INTERVAL:-30}

if (( $# == 0 )); then
  echo "Usage: $0 name=private_ip ..." >&2
  exit 1
fi

declare -A last

log() {
  printf '%s %s\n' "$(date -u '+%Y-%m-%d %H:%M:%S UTC')" "$*" | tee -a "$LOG_FILE"
}

while true; do
  for target in "$@"; do
    name=${target%%=*}
    ip=${target#*=}
    code=$(curl -s -o /dev/null --connect-timeout 3 --max-time 5 -w '%{http_code}' "http://$ip/")
    if [[ $code == 200 ]]; then
      if [[ ${last[$name]:-UP} == DOWN ]]; then
        log "RECOVERED $name ($ip) HTTP $code"
      else
        log "OK $name ($ip) HTTP $code"
      fi
      last[$name]=UP
    else
      log "ALERT $name ($ip) is DOWN, HTTP $code"
      logger -p user.err -t backend-health "$name ($ip) is DOWN, HTTP $code"
      last[$name]=DOWN
    fi
  done
  sleep "$INTERVAL"
done
