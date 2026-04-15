#!/bin/bash
set -euo pipefail

mkdir -p /var/log/nginx /run/nginx

if [[ -n "${DASFLAG:-}" ]]; then
  INSERT_FLAG="$DASFLAG"
  export DASFLAG=no_FLAG
elif [[ -n "${FLAG:-}" ]]; then
  INSERT_FLAG="$FLAG"
  export FLAG=no_FLAG
elif [[ -n "${GZCTF_FLAG:-}" ]]; then
  INSERT_FLAG="$GZCTF_FLAG"
  export GZCTF_FLAG=no_FLAG
else
  INSERT_FLAG="${STATIC_FLAG:-HelloCTF{ssti_lab}}"
fi

printf '%s' "$INSERT_FLAG" > /flag
chmod 644 /flag || true

cd /code
echo "[*] 启动 Gunicorn..."
gunicorn --workers 2 --threads 4 --timeout 120 -b 127.0.0.1:5000 wsgi:app &

echo "[*] 启动 ttyd..."
ttyd --writable -i 127.0.0.1 -p 7681 -b /terminal bash &

echo "[*] 启动 Nginx..."
exec nginx -g 'daemon off;'
