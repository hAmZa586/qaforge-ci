#!/usr/bin/env bash
set -uo pipefail
mkdir -p reports
COLLECTION=postman/restful-booker.postman_collection.json

if ! curl -fsS --max-time 20 https://restful-booker.herokuapp.com/ping -o /dev/null; then
  echo "::warning::restful-booker /ping failed; waiting 30s"
  sleep 30
fi

for attempt in 1 2; do
  echo "Newman attempt $attempt"
  if newman run "$COLLECTION" \
      --timeout-request 30000 --delay-request 300 \
      --reporters cli,htmlextra,json \
      --reporter-htmlextra-export reports/newman.html \
      --reporter-json-export reports/newman.json; then
    exit 0
  fi
  cp reports/newman.json "reports/newman-attempt$attempt.json" 2>/dev/null || true
  [ "$attempt" -lt 2 ] && sleep 20
done
echo "::error::API tests failed on both attempts"
exit 1
