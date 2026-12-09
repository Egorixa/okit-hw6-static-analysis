#!/usr/bin/env bash
# Запуск одной проверки: ci/run_check.sh <id> <команда...>
# Вывод идёт в консоль и в reports/logs/<id>.log, код возврата сохраняется в <id>.meta.
set -uo pipefail

id="$1"
shift

mkdir -p reports/logs
start=$(date +%s)

"$@" 2>&1 | tee "reports/logs/${id}.log"
code=${PIPESTATUS[0]}

{
  echo "command=$*"
  echo "code=${code}"
  echo "seconds=$(($(date +%s) - start))"
} > "reports/logs/${id}.meta"

exit "$code"
