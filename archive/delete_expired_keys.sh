#!/bin/bash

SERVICE_ACCOUNT="rag-chatbot-sa@rag-chatbot-project-470613.iam.gserviceaccount.com"

# List all keys sorted by validAfterTime descending (most recent first)
KEY_IDS=($(gcloud iam service-accounts keys list --iam-account=$SERVICE_ACCOUNT --format="json" | jq -r 'sort_by(.validAfterTime) | reverse | .[].name' | awk -F'/' '{print $NF}'))

# Keep the first 2 keys, delete the rest
KEYS_TO_DELETE=(${KEY_IDS[@]:2})

for key in "${KEYS_TO_DELETE[@]}"; do
  echo "Deleting key $key"
  gcloud iam service-accounts keys delete $key --iam-account=$SERVICE_ACCOUNT --quiet
  echo "Deleted key $key"
  sleep 1   # Optional throttle to avoid rate limiting
done

