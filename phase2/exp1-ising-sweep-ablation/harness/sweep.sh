#!/usr/bin/env bash
# EXP-ISING-SWEEP-ABLATION driver — run the UPSTREAM ising_main UNCHANGED across a steps_per_sample
# grid at a fixed (setting, n_chains, seed). Reuses rep2's exact paper-exact flag sets (run_all.sh).
# Touches NO upstream code. Outputs into runs/<run_name>_<ts>/ (gitignored).
#
#   harness/sweep.sh <std|hard> <n_chains> <seed> <steps1> [steps2 ...]
#
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/gpu_env.sh"                 # sets LD_LIBRARY_PATH (GPU) + UP
EXP="$(cd "$HERE/.." && pwd)"
RUNS="$EXP/runs"
mkdir -p "$RUNS"

SETTING="$1"; CHAINS="$2"; SEED="$3"; shift 3
STEPS_LIST=("$@")

# Paper-exact ISING flags shared by both settings (rep2 run_all.sh + pre-commitment CODON INSTANCE).
COMMON="--seq spike_protein --use_adaptive_gc_coeff --codon_freqs ecoli \
 --n_samples 10 --n_const_P_steps 5 --gc_coeff_adapt_mult 0.9 --no_plot --target_gc 0.5"
if [[ "$SETTING" == "std" ]]; then
  WEIGHTS="--beta_min 2.0 --beta_max 200 --P_min 2.0 --P_max 200 \
   --weight_usage 0.1 --weight_gc 1.0 --weight_repeat 0.1"
elif [[ "$SETTING" == "hard" ]]; then
  WEIGHTS="--beta_min 0.5 --beta_max 150 --P_min 4.0 --P_max 150 \
   --weight_usage 0.1 --weight_gc 2e4 --weight_repeat 0.2"
else
  echo "setting must be std|hard, got '$SETTING'" >&2; exit 2
fi

echo "## device check:"; "$UP/.venv/bin/python" -c "import jax; print('   JAX backend:', jax.default_backend(), jax.devices())"

for STEPS in "${STEPS_LIST[@]}"; do
  RN="$(printf 'is_%s_c%d_s%05d_seed%d' "$SETTING" "$CHAINS" "$STEPS" "$SEED")"
  echo "############ $RN  (steps_per_sample=$STEPS, K=$((10*STEPS)) sweeps)"
  ( cd "$UP" && time "$UP/.venv/bin/python" -m ising.ising_main $COMMON $WEIGHTS \
      --n_chains "$CHAINS" --seed "$SEED" --steps_per_sample "$STEPS" \
      --run_name "$RN" --output_dir "$RUNS" ) 2>&1 | tee "$RUNS/${RN}.log"
done
echo "############ sweep.sh DONE: $SETTING chains=$CHAINS seed=$SEED steps={${STEPS_LIST[*]}}"
