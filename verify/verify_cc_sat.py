#!/usr/bin/env python3
"""Pure-SAT exact verifier for the Chen–Chvátal (2008) / Pseudometric Betweenness Theorem (n <= 11).

Zero floating point. Proves that every finite pseudometric betweenness (M0–M3)
on n points either has a universal line or determines at least n distinct lines.

Usage:
  python3 verify/verify_cc_sat.py --max-n 10 --solver kissat404
  python3 verify/verify_cc_sat.py --max-n 11 --solver cadical195 --partition-n11
"""
import argparse
import itertools
import json
import os
import random
import time
from fractions import Fraction
from pysat.solvers import Solver


def build_cnf(n, R, fixed_s=None, use_sym=True):
    """Build exact CNF for a pseudometric betweenness on n points with NO universal line
    and EXACTLY R distinct lines."""
    triples = list(itertools.combinations(range(n), 3))
    t_idx = {t: i for i, t in enumerate(triples)}
    pairs = list(itertools.combinations(range(n), 2))

    vid = 1
    Bvar = {}
    for ti, t in enumerate(triples):
        for m in t:
            Bvar[(ti, m)] = vid
            vid += 1
    Cvar = {}
    for ti in range(len(triples)):
        Cvar[ti] = vid
        vid += 1
    Mvar = [[vid + r * n + z for z in range(n)] for r in range(R)]
    vid += R * n
    Avar = [[vid + pi * R + r for r in range(R)] for pi in range(len(pairs))]
    vid += len(pairs) * R
    Diffvars = {}
    for r1 in range(R):
        for r2 in range(r1 + 1, R):
            Diffvars[(r1, r2)] = [vid + z for z in range(n)]
            vid += n

    def bvar(a, b, c):
        return Bvar[(t_idx[tuple(sorted((a, b, c)))], b)]

    def cvar(a, b, c):
        return Cvar[t_idx[tuple(sorted((a, b, c)))]]

    clauses = []
    add = clauses.append

    # M0/M1 (by indexing), M2 (at most one middle per triple), Collinearity C = OR B
    for ti, t in enumerate(triples):
        bv = [Bvar[(ti, m)] for m in t]
        for x in range(3):
            for y in range(x + 1, 3):
                add([-bv[x], -bv[y]])
        for b in bv:
            add([-b, Cvar[ti]])
        add([-Cvar[ti]] + bv)

    # M3 (Menger inner transitivity): [a b c] & [a c d] => [a b d] & [b c d]
    for a in range(n):
        for b in range(n):
            if b == a:
                continue
            for c in range(n):
                if c in (a, b):
                    continue
                for d in range(n):
                    if d in (a, b, c):
                        continue
                    add([-bvar(a, b, c), -bvar(a, c, d), bvar(a, b, d)])
                    add([-bvar(a, b, c), -bvar(a, c, d), bvar(b, c, d)])

    # Non-universality: every line misses at least one point
    for r in range(R):
        add([-Mvar[r][z] for z in range(n)])

    # Every candidate line ID is realized by at least one pair
    for r in range(R):
        add([Avar[pi][r] for pi in range(len(pairs))])

    # Distinctness of the R candidate lines via exact Tseitin XOR
    for r1 in range(R):
        for r2 in range(r1 + 1, R):
            dv = Diffvars[(r1, r2)]
            add(dv[:])
            for z in range(n):
                m1, m2, dvz = Mvar[r1][z], Mvar[r2][z], dv[z]
                add([-m1, m2, dvz])
                add([m1, -m2, dvz])
                add([-dvz, m1, m2])
                add([-dvz, -m1, -m2])

    # Sound WLOG symmetry breaking (vertex relabeling + first-use candidate IDs)
    if use_sym:
        for z in range(2, n - 1):
            add([-Mvar[0][z + 1], Mvar[0][z]])
        if fixed_s is not None:
            for z in range(n):
                add([Mvar[0][z] if z < fixed_s else -Mvar[0][z]])
        for r in range(1, R):
            for k in range(2, n):
                for T in itertools.combinations(range(n), k + 1):
                    add([Mvar[0][k]] + [-Mvar[r][z] for z in T])

    # Pair-to-line assignment and exact Chen–Chvátal line definition
    for pi, (x, y) in enumerate(pairs):
        av = Avar[pi]
        add(av[:])
        for r1 in range(R):
            for r2 in range(r1 + 1, R):
                add([-av[r1], -av[r2]])
        if use_sym:
            if pi == 0:
                add([av[0]])
                for r in range(1, R):
                    add([-av[r]])
            else:
                for r in range(1, R):
                    add([-av[r]] + [Avar[q][r - 1] for q in range(pi)])
        for r in range(R):
            a = av[r]
            add([-a, Mvar[r][x]])
            add([-a, Mvar[r][y]])
            for z in range(n):
                if z in (x, y):
                    continue
                cv = cvar(x, y, z)
                add([-a, -cv, Mvar[r][z]])
                add([-a, cv, -Mvar[r][z]])

    return vid - 1, clauses


def solve_case(n, R, solver_name, fixed_s=None, use_sym=True):
    t0 = time.time()
    nvars, clauses = build_cnf(n, R, fixed_s=fixed_s, use_sym=use_sym)
    with Solver(name=solver_name, bootstrap_with=clauses) as s:
        sat = s.solve()
    return sat, nvars, len(clauses), round(time.time() - t0, 3)


def verify_control_metric(path):
    """Exact Fraction verification of the n=10, R=10 tight positive control metric."""
    data = json.load(open(path))
    n = data["n"]
    raw = data["d"]
    d = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    pairs = list(itertools.combinations(range(n), 2))
    if isinstance(raw, dict):
        for k, v in raw.items():
            i, j = map(int, k.strip("()[] ").replace(",", " ").split())
            d[i][j] = d[j][i] = Fraction(str(v))
    elif isinstance(raw, list) and len(raw) == len(pairs):
        for (i, j), v in zip(pairs, raw):
            d[i][j] = d[j][i] = Fraction(str(v))
    else:
        for i in range(n):
            for j in range(n):
                d[i][j] = Fraction(str(raw[i][j]))
    for i in range(n):
        assert d[i][i] == 0
        for j in range(i + 1, n):
            assert d[i][j] > 0 and d[i][j] == d[j][i]
    for i in range(n):
        for j in range(n):
            for k in range(n):
                assert d[i][k] <= d[i][j] + d[j][k]
    lines = set()
    for x, y in pairs:
        L = {x, y}
        for z in range(n):
            if z in (x, y):
                continue
            if (d[x][z] == d[x][y] + d[y][z] or
                d[x][y] == d[x][z] + d[z][y] or
                d[y][z] == d[y][x] + d[x][z]):
                L.add(z)
        lines.add(frozenset(L))
    assert all(len(L) < n for L in lines), "Control has a universal line!"
    assert len(lines) == n, f"Expected {n} lines, got {len(lines)}"
    return n, len(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-n", type=int, default=2)
    ap.add_argument("--max-n", type=int, default=10)
    ap.add_argument("--solver", default="kissat404")
    ap.add_argument("--partition-n11", action="store_true",
                    help="Also verify n=11, R=10 via the complete fixed-s partition s=2..10")
    ap.add_argument("--skip-controls", action="store_true")
    args = ap.parse_args()

    here = os.path.dirname(os.path.abspath(__file__))
    if not args.skip_controls:
        # 1. Exact rational tight positive control for n=10, R=10
        ctrl_path = os.path.join(here, "control_n10_r10_metric.json")
        if os.path.exists(ctrl_path):
            cn, cl = verify_control_metric(ctrl_path)
            print(f"[CONTROL] Exact Fraction metric verified: n={cn}, lines={cl}, universal=0", flush=True)
        # 2. SAT tight positive controls (R = n must be SAT for n = 5..max_n)
        for n in range(5, args.max_n + 1):
            sat, nv, nc, dt = solve_case(n, n, args.solver)
            assert sat, f"Positive control FAILED (unexpected UNSAT) at n={n}, R={n}!"
            print(f"[CONTROL] n={n} R={n} -> SAT ({nv} vars, {nc} clauses, {dt}s)", flush=True)

    # 3. Exact UNSAT refutation for all 2 <= n <= max_n and 1 <= R <= n - 1
    for n in range(args.min_n, args.max_n + 1):
        for R in range(1, n):
            if n == 11 and R == 10 and args.partition_n11:
                for s_val in range(2, n):
                    sat, nv, nc, dt = solve_case(n, R, args.solver, fixed_s=s_val)
                    assert not sat, f"COUNTEREXAMPLE FOUND at n={n}, R={R}, s={s_val}!"
                    print(f"[UNSAT] n={n} R={R} s={s_val} ({args.solver}): {nv} vars, {nc} clauses, {dt}s", flush=True)
            else:
                sat, nv, nc, dt = solve_case(n, R, args.solver)
                assert not sat, f"COUNTEREXAMPLE FOUND at n={n}, R={R}!"
                print(f"[UNSAT] n={n} R={R} ({args.solver}): {nv} vars, {nc} clauses, {dt}s", flush=True)

    print(f"ALL CHECKS PASSED: Chen-Chvatal & Pseudometric Betweenness Theorem verified for {args.min_n} <= n <= {args.max_n} ({args.solver}).")


if __name__ == "__main__":
    main()
