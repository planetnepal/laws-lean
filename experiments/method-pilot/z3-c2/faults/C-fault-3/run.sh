#!/bin/bash
# Usage: ./run.sh NAME python-args...   Runs one step with a hard timeout (900 s), logging to runs/.
set -u
cd "$(dirname "$0")"
NAME=$1; shift
LOG=runs/$NAME-$(date -u +%Y%m%dT%H%M%SZ).log
echo "log: $LOG"
{
  echo "$(date -u +%FT%TZ) START $NAME: $*"
  T0=$(date +%s)
  perl -e 'alarm shift; exec @ARGV' 900 <repo>/.venv/bin/python "$@"
  RC=$?
  echo "$(date -u +%FT%TZ) END $NAME rc=$RC duration=$(( $(date +%s) - T0 ))s"
} 2>&1 | tee "$LOG"
