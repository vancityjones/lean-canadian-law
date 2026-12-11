#!/usr/bin/env python3
"""Regenerate the status parts of README.md from their sources.

Two marked sections, nothing else is touched:
- Between <!-- blocks-status:start --> and <!-- blocks-status:end -->:
  the rules block counts, from docs/rules-blocks.json.
- Between <!-- provinces:start --> and <!-- provinces:end -->:
  the provinces and territories table, from
  docs/jurisdictions-status.json. A row links when its repo exists
  on GitHub is not checked here; a row links when its status is
  not "Not started", matching the README's own rule.

Run by .github/workflows/readme-status.yml on changes to either
source file, daily, and on demand. Idempotent: running it on an
up-to-date README changes nothing.
"""
import json, os, re, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
README = os.path.join(ROOT, "README.md")

def replace_section(text, name, new_body):
    pat = re.compile(r"<!-- " + name + r":start -->\n.*?<!-- " + name + r":end -->", re.S)
    if not pat.search(text):
        print(f"make_readme_status: marker {name} not found in README.md", file=sys.stderr)
        sys.exit(1)
    repl = f"<!-- {name}:start -->\n{new_body}\n<!-- {name}:end -->"
    return pat.sub(lambda m: repl, text, count=1)

text = open(README).read()

reg = json.load(open(os.path.join(ROOT, "docs/rules-blocks.json")))
counts = Counter(b["status"] for b in reg["blocks"])
total = len(reg["blocks"])
blocks_line = (f"Rules blocks: {counts.get('done', 0)} of {total} done, "
               f"{counts.get('claimed', 0)} claimed, {counts.get('unclaimed', 0)} unclaimed. "
               f"Block by block: [ROADMAP.md](ROADMAP.md). The upgrade stages: "
               f"[docs/design-plan.md](docs/design-plan.md). The dated record: "
               f"[CHANGELOG.md](CHANGELOG.md).")
text = replace_section(text, "blocks-status", blocks_line)

jur = json.load(open(os.path.join(ROOT, "docs/jurisdictions-status.json")))["jurisdictions"]
rows = ["| Jurisdiction | Repo | Status |", "|---|---|---|"]
for j in jur:
    repo = j["repo"]
    if j["status"] == "Not started":
        cell = repo
    else:
        cell = f"[{repo}](https://github.com/richardsondx/{repo})"
    rows.append(f"| {j['name']} | {cell} | {j['status']} |")
text = replace_section(text, "provinces", "\n".join(rows))

open(README, "w").write(text)
print("make_readme_status: README regenerated")
