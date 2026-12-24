#!/usr/bin/env bash
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO_ROOT"

echo "=== 1. Lean 4 pure-kernel soundness check (lean/ChenChvatalSoundness.lean) ==="
if command -v lean >/dev/null 2>&1; then
  lean --version
  lean lean/ChenChvatalSoundness.lean
  echo "Lean 4 check PASSED."
else
  echo "WARNING: 'lean' not found in PATH; skipping Lean kernel check."
fi

if [[ "${1:-}" == "--full" ]]; then
  echo "=== 2. Full exact SAT replay for n = 2..11 (kissat404) ==="
  python3 verify/verify_cc_sat.py --min-n 2 --max-n 11 --solver kissat404
else
  echo "=== 2. Fast exact SAT replay for n = 2..10 (kissat404; pass --full for n <= 11) ==="
  python3 verify/verify_cc_sat.py --min-n 2 --max-n 10 --solver kissat404
fi
echo "Replay PASSED."
