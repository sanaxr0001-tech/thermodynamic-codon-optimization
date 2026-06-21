#!/usr/bin/env bash
# TIER 2 — full GPU grid (512 chains), BOTH settings, seeds {42 discovery, 1, 7 held-out}.
# Runs the contemporaneous matched-seed baseline (2000 std / 4000 hard) at EVERY seed, plus the full
# down-sweep grid, so each candidate is judged per-seed against a same-seed baseline. Then re-benchmarks
# the measured-GPU sampler wall per config (time_sampler.py). All sequential (single GPU; no contention).
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SWEEP="$HERE/sweep.sh"

STD_GRID=(2000 1500 1000 750 500 250)
HARD_GRID=(4000 3000 2000 1000 500)

# seed 42 first (discovery, both settings), then held-out 1 and 7.
for SEED in 42 1 7; do
  echo "######################## SEED $SEED — STD ########################"
  bash "$SWEEP" std 512 "$SEED" "${STD_GRID[@]}"
  echo "######################## SEED $SEED — HARD ########################"
  bash "$SWEEP" hard 512 "$SEED" "${HARD_GRID[@]}"
done

echo "######################## MEASURED-GPU TIMING (P2.3.ii) ########################"
source "$HERE/gpu_env.sh"
"$UP/.venv/bin/python" "$HERE/time_sampler.py"

echo "######################## TIER 2 COMPLETE ########################"
