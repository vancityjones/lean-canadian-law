#!/bin/sh
# Build one shard's instrument modules, then kernel-check its proofs.
# Usage: sh tools/check-shard.sh Gen/en-acts-17.lean
# Exits 0 when every `by decide` theorem in the shard has been checked.
# Importing an instrument module on its own does not run these proofs;
# this script is what runs them.
set -e
cd "$(dirname "$0")/.."
f="${1:?shard file}"
mods=$(sed -En 's/^import (CaLaw\.(Acts|Regs)\.[A-Za-z0-9_.]*)$/\1/p' "$f" | tr '\n' ' ')
if [ -n "$mods" ]; then
  # shellcheck disable=SC2086
  lake build $mods
fi
lake env lean "$f"
