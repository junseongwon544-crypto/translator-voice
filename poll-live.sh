#!/bin/bash
set -u
cd "$(dirname "$0")" || exit 1
local_sha=$(sha256sum index.html | cut -d' ' -f1)
url="https://junseongwon544-crypto.github.io/translator-voice/?v=36"
for i in $(seq 1 30); do
  body=$(curl -sS -H 'Cache-Control: no-cache' "$url&nocache=$(date +%s)" 2>/dev/null)
  n=${#body}
  sha=$(printf '%s' "$body" | sha256sum | cut -d' ' -f1)
  icon=$(printf '%s' "$body" | grep -c 'rel="icon"')
  echo "$(date +%H:%M:%S) try=$i bytes=$n icon=$icon sha=$(printf '%s' "$sha" | cut -c1-12) local=$(printf '%s' "$local_sha" | cut -c1-12)"
  if [ "$icon" -ge 1 ] && [ "$sha" = "$local_sha" ]; then
    echo "MATCH local=$local_sha"
    exit 0
  fi
  sleep 8
done
echo "NO_MATCH local=$local_sha"
exit 1
