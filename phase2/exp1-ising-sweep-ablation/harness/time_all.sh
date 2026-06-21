#!/usr/bin/env bash
# P2.3.ii — re-benchmark measured-GPU sampler wall per config, ONE PROCESS PER CONFIG (avoids the
# kernel-accumulation OOM of the all-in-one timer). Aggregates jsonl -> runs/sampler_timing.json.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/gpu_env.sh"
EXP="$(cd "$HERE/.." && pwd)"
JSONL="$EXP/runs/sampler_timing.jsonl"
rm -f "$JSONL"

for steps in 2000 1500 1000 750 500 250; do "$UP/.venv/bin/python" "$HERE/time_one.py" std  "$steps"; done
for steps in 4000 3000 2000 1000 500;      do "$UP/.venv/bin/python" "$HERE/time_one.py" hard "$steps"; done

# aggregate jsonl -> json {card, tdp, configs:[...]}
"$UP/.venv/bin/python" - "$JSONL" "$EXP/runs/sampler_timing.json" <<'PY'
import json, sys
src, dst = sys.argv[1], sys.argv[2]
configs = [json.loads(l) for l in open(src) if l.strip()]
out = {"card": "NVIDIA GeForce RTX 4060 Laptop GPU", "tdp_max_w": 140.0, "tdp_def_w": 80.0,
       "n_chains": 512, "configs": configs}
json.dump(out, open(dst, "w"), indent=2)
print(f"aggregated {len(configs)} configs -> {dst}")
PY
echo "############ TIMING COMPLETE ############"
