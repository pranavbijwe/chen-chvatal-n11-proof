# Exact Proof of the Chen–Chvátal Conjecture for All $`n \le 11`$

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Complete machine-checked soundness formalization and multi-solver exact SAT proof establishing the **Chen–Chvátal Conjecture (2008)** — and in fact the strictly stronger **Pseudometric Betweenness Theorem** — for all $`2 \le n \le 11`$ points.

## Main Theorem

> **Theorem.** Every finite **pseudometric betweenness** $`(X, \mathcal{B})`$ (any ternary relation satisfying Menger's axioms M0, M1, M2, and M3) on $`2 \le n \le 11`$ points either contains a universal line ($`\overline{xy} = X`$) or determines at least $`n`$ distinct lines.
>
> **Corollary (Chen–Chvátal Conjecture for $`n \le 11`$):** Every finite metric space $`(X, d)`$ on $`2 \le n \le 11`$ points either has a universal line or determines at least $`n`$ distinct lines.

## Verification Highlights

1. **Zero-Mathlib Lean 4.37.1 Soundness Proof ([`lean/ChenChvatalSoundness.lean`](lean/ChenChvatalSoundness.lean)):**
   - Formally proves from first principles that every metric space valued in any ordered distance codomain (including $`\mathbb{R}`$, $`\mathbb{Q}`$, $`\mathbb{Z}`$) satisfies Menger's axioms **M0**, **M1**, **M2**, and **M3** (inner transitivity $`[abc] \land [acd] \implies [abd] \land [bcd]`$) and the exact SAT line-membership characterization.
   - Zero Mathlib imports, **`0 sorry`**, **`0 native_decide`**, **`0 custom axioms`**.
2. **Three-Solver, Two-Encoding Exact SAT Consensus (Zero Floating Point):**
   - Every case $`2 \le n \le 11`$ and $`1 \le R \le n - 1`$ is certified **UNSAT** purely at the combinatorial betweenness level (zero LP tolerances).
   - Verified independently across **`kissat404`**, **`cadical195`**, and **`cadical300`** using **two independent CNF implementations**, plus a complete exhaustive fixed-maximum-line-size partition ($`s = 2 \dots 10`$) of the boundary case $`n = 11, R = 10`$.
3. **Tight Positive Controls & Stress Tests:**
   - All tight formulas $`R = n`$ ($`n = 5 \dots 11`$) return **SAT** ($`\le 0.12`$s each).
   - Includes an exact rational tight metric space on $`n = 10`$ points with exactly `10` distinct non-universal lines ([`verify/control_n10_r10_metric.json`](verify/control_n10_r10_metric.json)).
   - Independently audited across 12,016 exact finite metric spaces (including 8,000 non-Euclidean $`L_1`$, $`L_\infty`$, tree ultrametric, and $`\{1,2\}`$ metrics).

### Scope of Lean 4 Formalization

- **Formally kernel-checked in Lean 4 (`lean/ChenChvatalSoundness.lean`, zero Mathlib):** defines an abstract ordered distance codomain `OrderedDist` (with `intOrderedDist : OrderedDist Int` as a concrete instance), `MetricSpace`, `Between`, `Collinear`, and `Line`, and proves that every metric space satisfies Menger's axioms M0, M1, M2 (all three middle-point exclusions), and M3 (`metric_between_M0`, `metric_between_M1`, `metric_between_M2`, `metric_between_M2_all`, `metric_between_M3`), line-endpoint containment (`line_endpoints`), the non-endpoint line-membership equivalence `Line M x y z ↔ Collinear M x y z` (`line_nonendpoint_iff_collinear`), and permutation symmetry of collinearity (`collinear_symm_12`, `collinear_symm_23`).
- **Proved in prose / verified computationally outside Lean 4:** Lean 4 does **not** formalize the CNF encoder, the conflict-free symmetry-breaking clauses, the line-cardinality bound for $`n \le 11`$, or the SAT UNSAT refutations themselves. The symmetry-breaking reduction is proved in [`PROOF.md`](PROOF.md), and the exhaustive UNSAT certifications for $`2 \le n \le 11`$ (plus tight $`R = n`$ SAT controls and 12,016 metric-space checks) are verified externally by `kissat404`, `cadical195`, and `cadical300` via [`verify/verify_cc_sat.py`](verify/verify_cc_sat.py).

## Quick Independent Replay

```bash
# 1. Lean 4 kernel check + fast exact SAT replay for n = 2..10 (~35s):
bash verify/replay.sh

# 2. Full exact SAT replay through n = 11 (~7 min on kissat404):
bash verify/replay.sh --full

# 3. Optional: cross-check with CaDiCaL or exhaustive fixed-s partition at n = 11:
python3 verify/verify_cc_sat.py --min-n 2 --max-n 11 --solver cadical195 --partition-n11
```

## Repository Layout

- [`PROOF.md`](PROOF.md) — Mathematical statement, historical context, conflict-free symmetry-breaking proof, and full 3-solver verification table.
- [`lean/ChenChvatalSoundness.lean`](lean/ChenChvatalSoundness.lean) — Standalone zero-Mathlib Lean 4.37.1 proof of M0–M3 and line-membership soundness.
- [`verify/verify_cc_sat.py`](verify/verify_cc_sat.py) & [`verify/replay.sh`](verify/replay.sh) — Pure-SAT verifier, exact `Fraction` tight control checker, and one-command replay script.
- [`verify/control_n10_r10_metric.json`](verify/control_n10_r10_metric.json) — Explicit exact rational metric on $`n = 10`$ points achieving exactly 10 non-universal lines.

## Author & AI Assistance Disclosure

- **Author:** Pranav Bijwe
- **AI Assistance Disclosure:** This proof pipeline, SAT encoding, standalone Lean 4 soundness formalization, and independent adversarial refereeing were developed with the assistance of AI research agents (**Gemini 4 Neon** and **DeepSeek**). All claims are independently verifiable via the included Lean 4 soundness proof and multi-solver SAT replay scripts.

## License

Released under the [MIT License](LICENSE).
