#!/bin/bash
LOG_FILE="${1:-/tmp/live_auth.log}"
TYPE="${2:-ssh}"
i=0

echo "[*] Canlı log üretimi başladı: $LOG_FILE (tip: $TYPE) — Ctrl+C ile durdur"

while true; do
  i=$((i+1))
  case "$TYPE" in
    ssh)
      TS="$(date '+%b %d %H:%M:%S')"
      echo "$TS soc-server sshd[$((1000+i))]: Failed password for root from 192.168.1.50 port 22 ssh2" >> "$LOG_FILE"
      ;;
    web)
      TS="$(date '+%d/%b/%Y:%H:%M:%S +0000')"
      echo "192.168.1.50 - - [$TS] \"GET /index.php?id=1' OR 1=1-- - HTTP/1.1\" 200 512 \"-\" \"sqlmap/1.7\"" >> "$LOG_FILE"
      ;;
    database)
      TS="$(date '+%Y-%m-%d %H:%M:%S')"
      echo "$TS [ERROR] Login failed for user 'root' from 192.168.1.50 (password: yes)" >> "$LOG_FILE"
      ;;
  esac
  sleep 2
done
