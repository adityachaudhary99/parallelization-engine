#!/bin/bash
# Wait for a TCP host:port to become available

set -e

HOST="$1"
PORT="$2"
TIMEOUT="${3:-30}"

if [ -z "$HOST" ] || [ -z "$PORT" ]; then
    echo "Usage: wait-for-it.sh <host> <port> [timeout]"
    exit 1
fi

echo "Waiting for $HOST:$PORT (timeout: ${TIMEOUT}s)..."

for i in $(seq 1 "$TIMEOUT"); do
    if nc -z "$HOST" "$PORT" 2>/dev/null; then
        echo "$HOST:$PORT is available."
        exit 0
    fi
    sleep 1
done

echo "Timeout: $HOST:$PORT not available after ${TIMEOUT}s"
exit 1
