#!/bin/sh
# Regenerate from the official source into a scratch directory and
# verify that every file the generator produces matches the
# committed tree byte for byte (Gen/, the generator's outputs in
# results/, CaLaw/Index.lean). Committed files the generator does
# not produce belong to later tools (the F2 family pass, the F4
# tracer, the F5 bill check, the F6 pilot) and are listed as a note,
# not a failure: their own runs are their check.
# Exit 0 means the generator's committed outputs are current.
# Needs the source clone (about 340 MB) under src-data/;
# fetch-source.sh gets it.
set -eu
cd "$(dirname "$0")/.."
if [ ! -d src-data/laws-lois-xml ]; then
  echo "source missing; running tools/fetch-source.sh first"
  sh tools/fetch-source.sh
fi
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/out/CaLaw" "$TMP/out/Gen" "$TMP/out/results"
python3 tools/generate.py parse --cache "$TMP/cache.json" >/dev/null
python3 tools/generate.py emit --cache "$TMP/cache.json" --out "$TMP/out" >/dev/null
fail=0
checked=0
for f in $(cd "$TMP/out" && find Gen results CaLaw/Acts CaLaw/Regs -type f | sort | grep -v '^results/counts.json$') CaLaw/Index.lean; do
  checked=$((checked + 1))
  if [ ! -f "$f" ]; then
    echo "MISSING in committed tree: $f"
    fail=1
  elif ! diff -q "$f" "$TMP/out/$f" >/dev/null; then
    echo "DIFFERS: $f"
    fail=1
  fi
done
echo "checked $checked generated files"
# results/counts.json is shared: the generator writes its keys and
# later tools (F2 family pass, F4 tracer, F5) add their own. The
# check for this one file is that every generator key matches the
# committed value; extra committed keys are the later tools'.
if ! python3 - "$TMP/out/results/counts.json" results/counts.json << 'PYEOF'
import json, sys
new = json.load(open(sys.argv[1])); old = json.load(open(sys.argv[2]))
def flat(d, p=""):
    out = {}
    for k, v in d.items():
        out.update(flat(v, p + k + ".") if isinstance(v, dict) else {p + k: v})
    return out
fn, fo = flat(new), flat(old)
bad = [k for k in fn if fo.get(k) != fn[k]]
if bad:
    print("counts.json generator keys differ:", bad[:10])
    sys.exit(1)
print("counts.json: all %d generator keys match" % len(fn))
PYEOF
then
  fail=1
fi
for f in $(find Gen results CaLaw/Acts CaLaw/Regs -type f | sort); do
  if [ ! -f "$TMP/out/$f" ]; then
    echo "note: $f is not a generator output (a later tool owns it)"
  fi
done
if [ "$fail" -eq 0 ]; then
  echo "regeneration check: PASS (every generated file matches a fresh regeneration)"
else
  echo "regeneration check: FAIL (see above)" >&2
  exit 1
fi
