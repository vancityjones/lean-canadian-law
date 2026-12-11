#!/usr/bin/env python3
"""Boundary-suite generator (see docs/lawyer-agent.md, Layer 2).

The golden cases are hand-picked examples. A threshold error of
one dollar, or a comparator flipped at exactly the threshold,
can pass every hand-picked case and still be wrong on the
inputs nobody tried. This generator derives the test points
mechanically from a block's encoded thresholds and comparators,
so the points exist whether or not anyone thought of them:

  - for every `excess` / `sub` node with a literal threshold T
    applied to a variable (or a sum of variables): the variable
    takes T-1, T, T+1;
  - for every `lesser` cap C over a rate phase-in
    lesser(C, r * excess(E, T)): the phase-in variable takes the
    cap-crossing points T + C/r - 1, T + C/r, T + C/r + 1 (exact
    fractions; the crossing is usually not an integer);
  - for every `lesser` of a variable and a literal C: the
    variable takes C-1, C, C+1;
  - every variable also takes 0 and a rich value (all thresholds
    cleared at once) on the other baseline, so a dropped floor
    deep in the phase-out is exercised;
  - the all-zero and all-rich environments themselves.

Each point is tested twice, once with the other variables at
zero and once with them rich (one variable at a time). Expected
values are computed here, in exact rational arithmetic, from
the rules JSON (the data of record), and emitted as Lean
theorems that evaluate the slice's own encoded formula with
`decide`, the way the golden cases are evaluated. A divergence
between the data of record and the rendered slice fails the
suite.

The generator also reports, per comparator node, whether at
least one generated case discriminates it: flipping that node
(lesser to greater, greater to lesser, excess to bare sub,
threshold T to T+1) changes the value at some generated point.
A comparator no case can discriminate is reported, not hidden.

Usage:
  python3 tools/boundary.py --rules results/stage1-cwb-rules.json \
      --module CaLaw.Rules.CanadaWorkersBenefit \
      --out tests/boundary/BoundaryCWB.lean \
      [--report report.json] [--open CaLaw.Rules.SomeBlock]

--open names the slice's own namespace when its rules are not at
top level (a slice rendered inside `namespace CaLaw.Rules.X`).

The emitted file is a test artifact. It is not imported by the
library (CaLaw.lean) and CI does not treat it as law; run it
with:  lake env lean tests/boundary/BoundaryCWB.lean
"""

import argparse
import copy
import json
import sys
from fractions import Fraction


# ---------------------------------------------------------------- AST

def walk(e, fn):
    if not isinstance(e, dict) or len(e) != 1:
        return
    (op, args), = e.items()
    fn(e, op, args)
    if op in ("excess", "sub", "lesser", "greater", "add", "mul"):
        walk(args[0], fn)
        walk(args[1], fn)
    elif op == "rate":
        walk(args[1], fn)


def vars_of(e, acc=None):
    if acc is None:
        acc = []
    def f(node, op, args):
        if op == "var" and args not in acc:
            acc.append(args)
    walk(e, f)
    return acc


def parse_frac(s):
    """Parse the JSON number encoding: '1395', '7.5', '1/6',
    '7.5/100' (a decimal over an integer)."""
    parts = str(s).split("/")
    v = Fraction(parts[0])
    for p in parts[1:]:
        v = v / Fraction(p)
    return v


def lit_value(node):
    if isinstance(node, dict) and set(node) == {"lit"}:
        try:
            return parse_frac(node["lit"])
        except Exception:
            return None
    return None


def evaluate(e, env):
    """Mirror of CaLaw.Rules.evalExpr on exact rationals.
    Unbound variables evaluate to 0, as in the Lean core."""
    (op, args), = e.items()
    if op == "lit":
        return parse_frac(args)
    if op == "var":
        return env.get(args, Fraction(0))
    if op == "add":
        return evaluate(args[0], env) + evaluate(args[1], env)
    if op == "sub":
        return evaluate(args[0], env) - evaluate(args[1], env)
    if op == "mul":
        return evaluate(args[0], env) * evaluate(args[1], env)
    if op == "rate":
        return parse_frac(args[0]) * evaluate(args[1], env)
    if op == "lesser":
        return min(evaluate(args[0], env), evaluate(args[1], env))
    if op == "greater":
        return max(evaluate(args[0], env), evaluate(args[1], env))
    if op == "excess":
        return max(Fraction(0), evaluate(args[0], env) - evaluate(args[1], env))
    raise ValueError(f"unknown op {op}")


# ---------------------------------------------------------------- points

def critical_points(formula):
    """var -> set of critical values (Fractions), plus the list of
    comparator nodes (paths) for the discrimination report."""
    crit = {}
    nodes = []

    def add(var, vals):
        crit.setdefault(var, set()).update(v for v in vals if v >= 0)

    def visit(e, op, args, path):
        if op in ("excess", "sub"):
            t = lit_value(args[1])
            if t is not None:
                for v in vars_of(args[0]):
                    add(v, [t - 1, t, t + 1])
                nodes.append((path, op, t))
        elif op in ("lesser", "greater"):
            a, b = args
            for side, other in ((a, b), (b, a)):
                c = lit_value(side)
                if c is None:
                    continue
                # lesser(var, C): the variable crosses the cap.
                ov = vars_of(other)
                if len(ov) == 1 and isinstance(other, dict) \
                        and set(other) == {"var"}:
                    add(ov[0], [c - 1, c, c + 1])
                # lesser(C, r * excess(E, T)): cap crossing.
                if isinstance(other, dict) and set(other) == {"rate"}:
                    r = parse_frac(other["rate"][0])
                    inner = other["rate"][1]
                    if isinstance(inner, dict) and set(inner) == {"excess"}:
                        t = lit_value(inner["excess"][1])
                        if t is not None and r > 0:
                            x = t + c / r
                            for v in vars_of(inner["excess"][0]):
                                add(v, [x - 1, x, x + 1])
                nodes.append((path, op, c))
    # walk with paths
    def rec(e, path):
        if not isinstance(e, dict) or len(e) != 1:
            return
        (op, args), = e.items()
        visit(e, op, args, path)
        if op in ("excess", "sub", "lesser", "greater", "add", "mul"):
            rec(args[0], path + (0,))
            rec(args[1], path + (1,))
        elif op == "rate":
            rec(args[1], path + (1,))
    rec(formula, ())
    return crit, nodes


def apply_mutation(formula, path, kind):
    """Return a mutated copy of the formula: flip the comparator
    at `path`, or shift its literal threshold by +1."""
    e = copy.deepcopy(formula)
    node = e
    for i in path:
        (op, args), = node.items()
        node = args[i]
    (op, args), = node.items()
    if kind == "flip":
        newop = {"lesser": "greater", "greater": "lesser",
                 "excess": "sub"}.get(op)
        if newop is None:
            return None
        node.clear()
        node[newop] = args
    elif kind == "shift":
        # shift the literal of this node by +1
        if op in ("excess", "sub"):
            args[1] = {"lit": str(parse_frac(args[1]["lit"]) + 1)}
        elif op in ("lesser", "greater"):
            for s in (0, 1):
                if lit_value(args[s]) is not None:
                    args[s] = {"lit": str(lit_value(args[s]) + 1)}
                    break
        node.clear()
        node[op] = args
    return e


# ---------------------------------------------------------------- emit

def amount_lit(fr):
    return f"⟨{fr.numerator}, {fr.denominator}⟩"


def env_lit(vs, env):
    parts = ", ".join(
        f'("{v}", {amount_lit(env.get(v, Fraction(0)))})' for v in vs)
    return f"[{parts}]"


def def_name(rule_id):
    return "rule_" + rule_id.replace("-", "_").replace(".", "_")


def slug(rule_id):
    return rule_id.replace("-", "_").replace(".", "_")


def generate(rules, module):
    lines = []
    report = {"rules": {}, "theorems": 0}
    all_vs = []
    for r in rules:
        if r.get("formula") is not None:
            for v in vars_of(r["formula"]):
                if v not in all_vs:
                    all_vs.append(v)
    for r in rules:
        f = r.get("formula")
        if f is None:
            continue
        vs = vars_of(f)
        crit, nodes = critical_points(f)
        lits = []
        walk(f, lambda n, op, a: lits.append(lit_value(n))
             if op == "lit" else None)
        maxlit = max([abs(x) for x in lits if x is not None] + [Fraction(0)])
        rich = Fraction(int(maxlit) * 10 + 100000)
        zero_env = {v: Fraction(0) for v in vs}
        rich_env = {v: rich for v in vs}
        cases = []
        seen_keys = set()

        def add_case(env):
            key = tuple(env.get(v, Fraction(0)) for v in vs)
            if key not in seen_keys:
                seen_keys.add(key)
                cases.append(dict(env))

        add_case(zero_env)
        add_case(rich_env)
        # One variable at a critical value; every other variable
        # ranges over {0, rich} in all combinations. A single
        # fixed baseline masks sum thresholds: with a co-summand
        # rich, the boundary of ani + aniS is never near its
        # threshold, and with the phase-in at zero the benefit
        # is zero on both sides of a phase-out boundary.
        import itertools
        for v in vs:
            others = [w for w in vs if w != v]
            for c in sorted(crit.get(v, set())):
                for combo in itertools.product(
                        [Fraction(0), rich], repeat=len(others)):
                    env = dict(zero_env)
                    env[v] = c
                    for w, val in zip(others, combo):
                        env[w] = val
                    add_case(env)
        # sum-boundary points: every variable of an add-excess at T
        def sum_points(e, op, args):
            if op in ("excess", "sub"):
                t = lit_value(args[1])
                if t is not None:
                    sv = vars_of(args[0])
                    if len(sv) > 1:
                        e1 = dict(zero_env)
                        e2 = dict(rich_env)
                        for v in sv:
                            e1[v] = t
                            e2[v] = t
                        add_case(e1)
                        add_case(e2)
        walk(f, sum_points)

        # discrimination: each comparator node, flipped and
        # shifted. A mutation no generated case discriminates is
        # then tested on a fixed-seed random sample: if it still
        # never differs, the mutation is reported as value-inert
        # on the sample (some flips genuinely cannot change the
        # value, e.g. a phase-in excess whose floor is subsumed
        # by the formula's outer excess).
        import random
        rng = random.Random(20261209)
        sample = []
        for _ in range(200):
            sample.append({v: Fraction(rng.randrange(0, int(rich) * 2))
                           for v in vs})
        disc = []
        for (path, op, val) in nodes:
            entry = {"path": list(path), "op": op, "value": str(val),
                     "flip_discriminated": False,
                     "shift_discriminated": False,
                     "flip_inert_on_sample": False,
                     "shift_inert_on_sample": False}
            for kind, key, ikey in (
                    ("flip", "flip_discriminated", "flip_inert_on_sample"),
                    ("shift", "shift_discriminated", "shift_inert_on_sample")):
                m = apply_mutation(f, path, kind)
                if m is None:
                    continue
                for env in cases:
                    if evaluate(m, env) != evaluate(f, env):
                        entry[key] = True
                        break
                if not entry[key]:
                    entry[ikey] = all(
                        evaluate(m, env) == evaluate(f, env)
                        for env in sample)
            disc.append(entry)
        report["rules"][r["id"]] = {
            "cases": len(cases), "comparators": disc}

        lines.append(f"-- {r['id']} ({r['provision']}): {len(cases)} cases")
        for i, env in enumerate(cases):
            expected = evaluate(f, env)
            lines.append(
                f"theorem boundary_{slug(r['id'])}_{i} : amountEq "
                f"(evalExpr {env_lit(vs, env)} "
                f"({def_name(r['id'])}.formula.getD (Expr.lit ⟨0, 1⟩))) "
                f"{amount_lit(expected)} = true := by decide")
            report["theorems"] += 1
        lines.append("")
    return lines, report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rules", required=True)
    ap.add_argument("--module", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--report")
    ap.add_argument("--open", default="",
                    help="namespace to open, for a slice whose rules sit "
                         "in their own namespace (e.g. CaLaw.Rules.OasAllowance)")
    args = ap.parse_args()

    data = json.load(open(args.rules))
    rules = data["rules"] if isinstance(data, dict) else data
    body, report = generate(rules, args.module)
    header = [
        "-- GENERATED by tools/boundary.py from the rules JSON named",
        "-- in the run record. Do not edit by hand; regenerate.",
        "-- Test artifact only: not imported by CaLaw.lean, not law.",
        f"import {args.module}",
        "open CaLaw.Rules" + (f" {args.open}" if args.open else ""),
        "set_option maxRecDepth 8192",
        "set_option maxHeartbeats 0",
        "",
    ]
    with open(args.out, "w") as fh:
        fh.write("\n".join(header + body) + "\n")
    if args.report:
        json.dump(report, open(args.report, "w"), indent=1)
    print(f"boundary suite: {report['theorems']} theorems over "
          f"{len(report['rules'])} formula rules")
    for rid, rr in report["rules"].items():
        for c in rr["comparators"]:
            for kind in ("flip", "shift"):
                if not c[f"{kind}_discriminated"]:
                    note = ("value-inert on the 200-point random sample "
                            "as well" if c[f"{kind}_inert_on_sample"]
                            else "NOT discriminated and not inert on "
                                 "the random sample: suite gap")
                    print(f"NOTE {rid}: comparator {c['op']} {c['value']} "
                          f"at {c['path']}: {kind} {note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
