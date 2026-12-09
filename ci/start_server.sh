#!/usr/bin/env bash
set -euo pipefail

port="${SERVER_PORT:-7000}"
java_bin="${JAVA_HOME:+$JAVA_HOME/bin/}java"
mkdir -p reports/logs

cd server
nohup sh -c "tail -f /dev/null | '$java_bin' -jar HomeTask04Java.jar $port" \
  > ../reports/logs/server.log 2>&1 &

for _ in $(seq 1 30); do
  if curl -sS --fail -X POST -H "Content-Type: application/json" \
    -d '{"login":"warmup_user","password":"warmup_password"}' \
    "http://localhost:${port}/register" 2>/dev/null; then
    echo
    exit 0
  fi
  sleep 1
done

echo "Сервер не ответил на /register за 30 с" >&2
cat ../reports/logs/server.log >&2
exit 1
