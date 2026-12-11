#!/bin/sh
# Check the next N unchecked shards, sequentially, appending PASS or
# FAIL lines to results/build-log.txt. Used because very long build
# sessions get killed in this environment; small batches resume from
# the log. Usage: sh tools/build-batch.sh [N]   (default 12)
# Exit status: 0 only if every shard in the batch passed.
cd "$(dirname "$0")/.."
export PATH="$HOME/.elan/bin:$PATH"
N="${1:-12}"
TMPD="$(mktemp -d)"
trap 'rm -rf "$TMPD"' EXIT INT TERM
FAILED=0
grep '^PASS ' results/build-log.txt | sed 's/^PASS //' | sort > "$TMPD/passed.txt"
ls Gen/*.lean | sort > "$TMPD/allshards.txt"
comm -13 "$TMPD/passed.txt" "$TMPD/allshards.txt" | head -n "$N" > "$TMPD/batch.txt"
echo "batch: $(wc -l < "$TMPD/batch.txt") shards"
while IFS= read -r f; do
  if sh tools/check-shard.sh "$f"; then
    echo "PASS $f" >> results/build-log.txt
  else
    echo "FAIL $f" >> results/build-log.txt
    FAILED=1
  fi
  echo "done $f"
done < "$TMPD/batch.txt"
echo "BATCH DONE"
grep -c '^PASS' results/build-log.txt
if [ "$FAILED" -ne 0 ]; then
  exit 1
fi
