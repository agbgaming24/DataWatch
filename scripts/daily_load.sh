#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 || ! -f "$1" ]]; then
  echo "Usage: $0 <csv-file>" >&2
  exit 2
fi

: "${DATAWATCH_API_URL:=http://localhost:8000}"
: "${DATAWATCH_EMAIL:?Set DATAWATCH_EMAIL}"
: "${DATAWATCH_PASSWORD:?Set DATAWATCH_PASSWORD}"
: "${PYTHON:=python3}"
export DATAWATCH_EMAIL DATAWATCH_PASSWORD
api="${DATAWATCH_API_URL%/}/api/v1"

token=$(
  "$PYTHON" -c 'import json, os; print(json.dumps({"email": os.environ["DATAWATCH_EMAIL"], "password": os.environ["DATAWATCH_PASSWORD"]}))' |
  curl --fail-with-body --silent --show-error \
    -H "Content-Type: application/json" --data @- "$api/auth/login" |
  "$PYTHON" -c 'import json, sys; print(json.load(sys.stdin)["access_token"])'
)

curl --fail-with-body --silent --show-error \
  -H "Authorization: Bearer $token" \
  -F "file=@$1;type=text/csv" \
  "$api/loads"
echo