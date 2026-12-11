#!/bin/sh
# Parallel variant of build-all.sh, used for the verification run
# recorded in results/build-log.txt. Same check per shard
# (`lake env lean <shard>`), two shards at a time to bound memory.
# build-all.sh remains the canonical sequential version.
# Exit status: 0 only if every shard passed.
set -e
cd "$(dirname "$0")/.."
lake build CaLaw
FAILED=0
if ! ls Gen/*.lean | xargs -P 2 -I{} sh -c 'echo "== checking $1"; sh tools/check-shard.sh "$1" && echo "PASS $1" || { echo "FAIL $1"; exit 1; }' _ {}; then
  FAILED=1
fi
if [ "$FAILED" -ne 0 ]; then
  echo "PARALLEL BUILD DONE: FAILURES PRESENT"
  exit 1
fi
echo "PARALLEL BUILD DONE"
