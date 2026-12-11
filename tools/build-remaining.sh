#!/bin/sh
# Recovery run after the first parallel build died mid-shard-27 and
# two heavy shards (en-acts-17, en-acts-18) failed under parallelism.
# 1. Re-check the two failed shards sequentially.
# 2. Check every shard with no PASS in results/build-log.txt, two at
#    a time. Output goes to results/build-log-2.txt.
# Exit status: 0 only if every shard checked here passed.
cd "$(dirname "$0")/.."
export PATH="$HOME/.elan/bin:$PATH"
TMPD="$(mktemp -d)"
trap 'rm -rf "$TMPD"' EXIT INT TERM
FAILED=0
for f in Gen/en-acts-17.lean Gen/en-acts-18.lean; do
  echo "== sequential recheck $f"
  if sh tools/check-shard.sh "$f"; then
    echo "PASS $f"
  else
    echo "FAIL $f"
    FAILED=1
  fi
done
grep '^PASS ' results/build-log.txt | sed 's/^PASS //' | sort > "$TMPD/passed.txt"
ls Gen/*.lean | sort > "$TMPD/allshards.txt"
comm -13 "$TMPD/passed.txt" "$TMPD/allshards.txt" | grep -v -E 'en-acts-1[78]\.lean' > "$TMPD/remaining.txt"
echo "remaining shards: $(wc -l < "$TMPD/remaining.txt")"
if ! xargs -P 2 -I{} sh -c 'echo "== checking $1"; sh tools/check-shard.sh "$1" && echo "PASS $1" || { echo "FAIL $1"; exit 1; }' _ {} < "$TMPD/remaining.txt"; then
  FAILED=1
fi
if [ "$FAILED" -ne 0 ]; then
  echo "RECOVERY BUILD DONE: FAILURES PRESENT"
  exit 1
fi
echo "RECOVERY BUILD DONE"
