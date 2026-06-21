#!/usr/bin/env bash
# rep2 — reproduce Table 2 at paper-exact configs (both settings, all 3 methods, 512 chains).
# Runs the UPSTREAM pipelines unchanged; outputs into runs/ (gitignored).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
UP="$HERE/../../upstream"
RUNS="$HERE/runs"
mkdir -p "$RUNS"
cd "$UP"

POTTS="--seq spike_protein --anneal --use_adaptive_gc_coeff --codon_freqs ecoli \
 --n_chains 512 --n_samples 10 --steps_per_sample 1 --gc_coeff_adapt_mult 1.0 --seed 42 --no_plot \
 --beta_min 0.3 --beta_max 100 --target_gc 0.5"
ISING="--seq spike_protein --use_adaptive_gc_coeff --codon_freqs ecoli \
 --n_chains 512 --n_samples 10 --n_const_P_steps 5 --gc_coeff_adapt_mult 0.9 --seed 42 --no_plot --target_gc 0.5"

echo "############ POTTS — standard"
( time uv run python -m potts.main $POTTS --weight_usage 0.1 --weight_gc 1.0 --weight_repeat 0.1 \
    --run_name potts_std --output_dir "$RUNS" ) 2>&1 | tee "$RUNS/potts_std.log"

echo "############ POTTS — hard"
( time uv run python -m potts.main $POTTS --weight_usage 0.1 --weight_gc 2e4 --weight_repeat 0.2 \
    --run_name potts_hard --output_dir "$RUNS" ) 2>&1 | tee "$RUNS/potts_hard.log"

echo "############ ISING — standard"
( time uv run python -m ising.ising_main $ISING --steps_per_sample 2000 --beta_min 2.0 --beta_max 200 \
    --P_min 2.0 --P_max 200 --weight_usage 0.1 --weight_gc 1.0 --weight_repeat 0.1 \
    --run_name ising_std --output_dir "$RUNS" ) 2>&1 | tee "$RUNS/ising_std.log"

echo "############ ISING — hard"
( time uv run python -m ising.ising_main $ISING --steps_per_sample 4000 --beta_min 0.5 --beta_max 150 \
    --P_min 4.0 --P_max 150 --weight_usage 0.1 --weight_gc 2e4 --weight_repeat 0.2 \
    --run_name ising_hard --output_dir "$RUNS" ) 2>&1 | tee "$RUNS/ising_hard.log"

echo "############ GA — both settings (run_spike.py does Fox + hard)"
( time uv run python qodon/fast_ga/run_spike.py ) 2>&1 | tee "$RUNS/ga.log"

echo "############ DONE — summarize with: uv run python $HERE/summarize.py"
