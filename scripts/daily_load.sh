#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 || ! -f "$1" ]]; then
  echo "Usage: $0 <csv-file>" >&2
  exit 2
fi

: "${DATAWATCH_API_URL:=http://localhost:8000}"
: "${DATAWATCH_TOKEN:?Set DATAWATCH_TOKEN to a valid bearer token}"

curl --fail-with-body --silent --show-error \
  -X POST "${DATAWATCH_API_URL%/}/api/v1/loads" \
  -H "Authorization: Bearer ${DATAWATCH_TOKEN}" \
  -F "file=@$1;type=text/csv"
