#!/usr/bin/env python3
"""Split a generated proof shard into two at an instrument boundary.

Usage: python3 tools/split-shard.py Gen/en-acts-17.lean

Writes Gen/en-acts-17.lean (first half) and Gen/en-acts-17b.lean
(second half). Used when one shard exceeds what one Lean process
can check in 6 GB.

A current shard is a list of instrument imports plus three theorems
per instrument. The two halves keep the imports for the instruments
they prove. An old monolithic shard (inline `def instr_`) is split
on instrument blocks, as before.
"""
import sys

def split_old(path, lines):
    hdr_end = lines.index("namespace CaLaw.Gen") + 1
    header = lines[:hdr_end]
    body = [l for l in lines[hdr_end:] if l.strip() != "end CaLaw.Gen"]
    blocks, cur = [], []
    for l in body:
        if l.startswith("def instr_") and cur and any(x.startswith("theorem") for x in cur):
            blocks.append(cur)
            cur = [l]
        else:
            cur.append(l)
    if cur:
        blocks.append(cur)

    def render(bl):
        out = list(header) + [""]
        for b in bl:
            out += b + [""]
        out.append("end CaLaw.Gen")
        return "\n".join(out) + "\n"

    return blocks, render

def split_checks(lines):
    """Pair each instrument import with its three theorems."""
    fixed, imports = [], []
    in_body = False
    groups, cur = [], []
    for l in lines:
        if l.strip() == "namespace CaLaw.Gen":
            in_body = True
            fixed.append(l)
            continue
        if not in_body:
            if l.startswith("import CaLaw.Acts.") or l.startswith("import CaLaw.Regs."):
                imports.append(l)
            elif l.strip() != "end CaLaw.Gen":
                fixed.append(l)
            continue
        if l.strip() == "end CaLaw.Gen":
            if cur:
                groups.append(cur)
            continue
        if not l.strip():
            if cur:
                groups.append(cur)
                cur = []
            continue
        cur.append(l)
    if len(imports) != len(groups):
        raise SystemExit("import count %d != theorem groups %d" % (len(imports), len(groups)))

    def render(pairs):
        # `fixed` is the header with instrument imports removed:
        # comments, Basic/Index imports, options, then the namespace line.
        head, tail, seen_import = [], [], False
        for l in fixed:
            if l.startswith("import "):
                head.append(l)
                seen_import = True
            elif not seen_import:
                head.append(l)
            else:
                tail.append(l)
        out = head + [imp for imp, _ in pairs] + tail + [""]
        for _, thms in pairs:
            out += thms + [""]
        out.append("end CaLaw.Gen")
        return "\n".join(out) + "\n"

    blocks = list(zip(imports, groups))
    return blocks, render

def main():
    path = sys.argv[1]
    lines = open(path, encoding="utf-8").read().splitlines()
    old = any(l.startswith("def instr_") for l in lines)
    blocks, render = split_old(path, lines) if old else split_checks(lines)
    total = sum(len("\n".join(b if old else b[1])) for b in blocks)
    acc, cut = 0, 0
    for i, b in enumerate(blocks):
        acc += len("\n".join(b if old else b[1]))
        if acc >= total / 2:
            cut = i + 1
            break
    open(path, "w", encoding="utf-8").write(render(blocks[:cut]))
    pathb = path.replace(".lean", "b.lean")
    open(pathb, "w", encoding="utf-8").write(render(blocks[cut:]))
    print("%s: %d blocks; %s: %d blocks" % (path, cut, pathb, len(blocks) - cut))

if __name__ == "__main__":
    main()
