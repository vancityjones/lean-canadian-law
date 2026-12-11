#!/bin/sh
# Build the hand-written library (Basic, Index, Constitution, Rules),
# then kernel-check every generated shard. A shard passes when
# `lake env lean <shard>` exits 0: every `by decide` theorem in it
# has been checked by the Lean kernel. The shard imports instrument
# data modules; importing one of those modules does not run these proofs.
# Usage: sh tools/build-all.sh [jobs]   (default 1, sequential;
# the verification run recorded in results/build-log.txt used 2)
# Exit status: 0 only if every shard passed. Every shard is
# checked and every PASS/FAIL line printed even when some fail.
set -e
cd "$(dirname "$0")/.."
JOBS="${1:-1}"
lake build CaLaw
FAILED=0
if [ "$JOBS" -gt 1 ]; then
  if ! ls Gen/*.lean | xargs -P "$JOBS" -I{} sh -c 'sh tools/check-shard.sh "$1" && echo "PASS $1" || { echo "FAIL $1"; exit 1; }' _ {}; then
    FAILED=1
  fi
else
  for f in Gen/*.lean; do
    if sh tools/check-shard.sh "$f"; then
      echo "PASS $f"
    else
      echo "FAIL $f"
      FAILED=1
    fi
  done
fi
if [ "$FAILED" -ne 0 ]; then
  echo "BUILD-ALL DONE: FAILURES PRESENT"
  exit 1
fi
echo "BUILD-ALL DONE"
