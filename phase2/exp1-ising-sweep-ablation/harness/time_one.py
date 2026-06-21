#!/usr/bin/env python3
"""P2.3.ii helper — time the Ising SAMPLER for ONE (setting, steps) config, append one JSON line.

Process-per-config (vs the all-in-one time_sampler.py, which OOM'd because XLA keeps every distinct
steps-value's compiled kernel resident in the 8 GB GPU). A fresh process per config = clean GPU memory,
exactly like the grid runs. Times warmup(compile+run) + 3 cached runs (block_until_ready), takes min.
Energy = min_wall x TDP. Appends to runs/sampler_timing.jsonl.

  source harness/gpu_env.sh && python harness/time_one.py <std|hard> <steps>
"""
import argparse
import json
import pathlib
import sys
import time

EXP = pathlib.Path(__file__).resolve().parents[1]
UP = EXP.parents[1] / "upstream"
sys.path.insert(0, str(UP))

import jax              # noqa: E402
import jax.numpy as jnp  # noqa: E402

from problem import SPIKE_PROTEIN_SEQ, create_metrics_fn, compute_unary_biases  # noqa: E402
from script_utils import create_problem_from_args  # noqa: E402
from ising.ising_model import run_ising_annealing  # noqa: E402

SEQ = SPIKE_PROTEIN_SEQ.replace(" ", "").upper()
N_CHAINS, N_SAMPLES, N_CONST_P = 512, 10, 5
TDP_MAX, TDP_DEF = 140.0, 80.0   # RTX 4060 Laptop max / default (rep3 used 140 W)

SETTINGS = {
    "std":  dict(beta=(2.0, 200.0), P=(2.0, 200.0), w_gc=1.0,  w_rep=0.1, base=2000),
    "hard": dict(beta=(0.5, 150.0), P=(4.0, 150.0), w_gc=2.0e4, w_rep=0.2, base=4000),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("setting", choices=["std", "hard"])
    ap.add_argument("steps", type=int)
    a = ap.parse_args()
    cfg = SETTINGS[a.setting]
    assert jax.default_backend() == "gpu", "GPU not active — source harness/gpu_env.sh"

    ns = argparse.Namespace(seq=SEQ, weight_usage=0.1, weight_repeat=cfg["w_rep"],
                            target_gc=0.5, weight_gc=cfg["w_gc"], codon_freqs="ecoli")
    prob = create_problem_from_args(ns)
    _, Ks = compute_unary_biases(prob)
    N = sum(max(int(k) - 1, 0) for k in Ks)
    betas = jnp.logspace(jnp.log10(cfg["beta"][0]), jnp.log10(cfg["beta"][1]), N_SAMPLES)
    Ps = jnp.concatenate([jnp.full(N_CONST_P, cfg["P"][0]),
                          jnp.logspace(jnp.log10(cfg["P"][0]), jnp.log10(cfg["P"][1]), N_SAMPLES - N_CONST_P)])
    mfn = create_metrics_fn(prob)
    key = jax.random.key(42)

    def run():
        fs, st, mr = run_ising_annealing(prob, key, n_chains=N_CHAINS, steps_per_beta=a.steps,
                                         betas=betas, Ps=Ps, gc_coeff_adapt_mult=jnp.array(0.9),
                                         only_return_final=True, metrics=mfn)
        return fs

    t0 = time.time(); jax.block_until_ready(run()); t_warm = time.time() - t0
    ts = []
    for _ in range(3):
        t0 = time.time(); jax.block_until_ready(run()); ts.append(time.time() - t0)
    t_run = min(ts)
    rec = dict(setting=a.setting, steps_per_sample=a.steps, K=N_SAMPLES * a.steps, n_spins=N,
               n_chains=N_CHAINS, warmup_s=t_warm, timed_s=t_run, timed_all=ts,
               energy_J_140w=t_run * TDP_MAX, energy_J_80w=t_run * TDP_DEF,
               is_baseline=(a.steps == cfg["base"]))
    with open(EXP / "runs" / "sampler_timing.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(f"  {a.setting:>4} steps={a.steps:>5} K={N_SAMPLES*a.steps:.0e}  warmup {t_warm:6.2f}s  "
          f"timed {t_run*1e3:8.1f} ms  E@140W {t_run*TDP_MAX:7.2f} J")


if __name__ == "__main__":
    main()
