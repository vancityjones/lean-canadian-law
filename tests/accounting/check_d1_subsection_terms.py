#!/usr/bin/env python3
"""Regression check for D1 in tools/accounting.py (finding #17).

Run from the repo root after sh tools/fetch-source.sh:
    python3 tests/accounting/check_d1_subsection_terms.py
Exits 0 when D1 flags the two known unlinked uses of terms defined in a
subsection's own text, and stays silent on a pointer definition.
"""
import json, os, subprocess, sys, tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
XML = os.path.join(REPO, "src-data", "laws-lois-xml", "eng", "acts")


def d1(act, xml):
    rules = json.load(open(os.path.join(REPO, "results", "f6-rules.json")))[act]
    with tempfile.TemporaryDirectory() as tmp:
        rp, op = os.path.join(tmp, "rules.json"), os.path.join(tmp, "out.json")
        json.dump(rules, open(rp, "w"))
        subprocess.run([sys.executable, os.path.join(REPO, "tools", "accounting.py"),
                        "--rules", rp, "--xml", os.path.join(XML, xml), "--out", op],
                       capture_output=True)
        rep = json.load(open(op))
    return rep, {(f["rule"], f.get("target")) for f in rep["flags"] if f["check"] == "D1"}


cc, cc_flags = d1("C-46", "C-46.xml")
assert cc["terms"].get("counsel") == ["CC-22-3"], cc["terms"]
assert ("CC-22-1", "CC-22-3") in cc_flags, cc_flags

ita, ita_flags = d1("I-3.3", "I-3.3.xml")
assert ("ITA-245-4", "ITA-245-1TR") in ita_flags, "transaction in s. 245(4)"
# s. 248(1) "taxable capital gain" points to s. 38: no link back required.
assert ("ITA-38-A", "ITA-248-TCG") not in ita_flags
print("D1 subsection-term checks pass")
