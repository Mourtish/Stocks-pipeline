#!/usr/bin/env bash
# Runs the ingest Lambda for each of the past 14 days.
for i in $(seq 14 -1 1); do
  day=$(TZ=America/New_York date -d "$i days ago" +%F)
  echo -n "$day: "
  aws lambda invoke --function-name stocks-pipeline-ingest --region us-east-2 \
    --cli-binary-format raw-in-base64-out \
    --payload "{\"date\":\"$day\"}" /tmp/out.json >/dev/null && cat /tmp/out.json
  echo
  sleep 13
done
