#!/usr/bin/env bash
# Сервер для системных тестов в фоне и служебный пользователь warmup_user:
# на пустой базе первая сессия равна 0, а AccountManager.call_register считает 0 неуспехом.
set -euo pipefail

port="${SERVER_PORT:-7000}"
java_bin="${JAVA_HOME:+$JAVA_HOME/bin/}java"
mkdir -p reports/logs

cd server
# Сервер читает команды из stdin, tail держит stdin открытым.
nohup sh -c "tail -f /dev/null | '$java_bin' -jar HomeTask04Java.jar $port" \
  > ../reports/logs/server.log 2>&1 &

for _ in $(seq 1 30); do
  if curl -s -o /dev/null "http://localhost:${port}/"; then
    break
  fi
  sleep 1
done

curl -sS --fail -X POST -H "Content-Type: application/json" \
  -d '{"login":"warmup_user","password":"warmup_password"}' \
  "http://localhost:${port}/register"
echo
