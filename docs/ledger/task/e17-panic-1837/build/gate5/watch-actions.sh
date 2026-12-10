#!/bin/bash
# Watcher for E17 Actions render run 48454769531.
# Polls every 5 min; prints state changes; exits when the run completes.
source ~/workspace/studio-work/gh-env.sh
RUN=48454769531
prev=""
for i in $(seq 1 55); do
  line=$(gh run view $RUN --repo mojeroshd/kit-builder --json status,conclusion --jq '"\(.status) \(.conclusion // "-")"' 2>/dev/null || echo "query-failed -")
  if [ "$line" != "$prev" ]; then echo "$(date -u +%H:%M:%S) run $RUN: $line"; prev="$line"; fi
  case "$line" in
    completed*) echo "FINAL: $line"; exit 0;;
  esac
  sleep 300
done
echo "watcher cap reached; last state: $prev"
