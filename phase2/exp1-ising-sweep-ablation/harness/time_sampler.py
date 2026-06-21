#!/usr/bin/env python3
"""P2.3.ii — MEASURED-GPU energy, re-benchmarked at EACH steps_per_sample config (never 648/c).

Mirrors rep3 measure_gpu.py exactly (same problem construction, same warmup+cached block_until_ready
timing) but sweeps steps_per_sample for BOTH settings on 512 chains. Times ONLY the sampler kernel
(run_ising_annealing) — the clean per-config wall — not the full main (which adds host SeqScorer/IO).
Energy = timed_wall x TDP(card). We report at TDP=140 W (RTX 4060 Laptop max, matching rep3) and also
keep the 80 W default for reference. Writes runs/sampler_timing.json.

Run with the GPU env active:  source harness/gpu_env.sh && python harness/time_sampler.py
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
N_CHAINS = 512
N_SAMPLES = 10
N_CONST_P = 5
TDP_MAX = 140.0   # W, RTX 4060 Laptop max (rep3 convention)
TDP_DEF = 80.0    # W, default

SETTINGS = {
    # setting: (beta_min, beta_max, P_min, P_max, weight_gc, weight_repeat, baseline_steps, grid)
    "std":  dict(beta=(2.0, 200.0), P=(2.0, 200.0), w_gc=1.0,  w_rep=0.1,
                 base=2000, grid=[2000, 1500, 1000, 750, 500, 250]),
    "hard": dict(beta=(0.5, 150.0), P=(4.0, 150.0), w_gc=2.0e4, w_rep=0.2,
                 base=4000, grid=[4000, 3000, 2000, 1000, 500]),
}


def make_args(cfg):
    return argparse.Namespace(seq=SEQ, weight_usage=0.1, weight_repeat=cfg["w_rep"],
                              target_gc=0.5, weight_gc=cfg["w_gc"], codon_freqs="ecoli")


def timeit(fn, repeats=3):
    # warmup (compile + run)
    t0 = time.time(); jax.block_until_ready(fn()); t_warm = time.time() - t0
    # timed (cache hot) — take the min of a few to reject scheduler noise
    ts = []
    for _ in range(repeats):
        t0 = time.time(); jax.block_until_ready(fn()); ts.append(time.time() - t0)
    return t_warm, min(ts), ts


def main():
    print("JAX devices:", jax.devices(), "| backend:", jax.default_backend())
    assert jax.default_backend() == "gpu", "GPU not active — source harness/gpu_env.sh first"
    key = jax.random.key(42)
    out = {"card": "NVIDIA GeForce RTX 4060 Laptop GPU", "tdp_max_w": TDP_MAX,
           "tdp_def_w": TDP_DEF, "n_chains": N_CHAINS, "configs": []}

    for sname, cfg in SETTINGS.items():
        prob = create_problem_from_args(make_args(cfg))
        _, Ks = compute_unary_biases(prob)
        N = sum(max(int(k) - 1, 0) for k in Ks)
        betas = jnp.logspace(jnp.log10(cfg["beta"][0]), jnp.log10(cfg["beta"][1]), N_SAMPLES)
        Ps = jnp.concatenate([jnp.full(N_CONST_P, cfg["P"][0]),
                              jnp.logspace(jnp.log10(cfg["P"][0]), jnp.log10(cfg["P"][1]), N_SAMPLES - N_CONST_P)])
        mfn = create_metrics_fn(prob)
        print(f"\n=== {sname}  N_spins={N} (paper 3147) ===")
        for steps in cfg["grid"]:
            def run(steps=steps):
                fs, st, mr = run_ising_annealing(prob, key, n_chains=N_CHAINS, steps_per_beta=steps,
                                                 betas=betas, Ps=Ps, gc_coeff_adapt_mult=jnp.array(0.9),
                                                 only_return_final=True, metrics=mfn)
                return fs
            t_warm, t_run, ts = timeit(run)
            K = N_SAMPLES * steps
            rec = dict(setting=sname, steps_per_sample=steps, K=K, n_spins=N,
                       warmup_s=t_warm, timed_s=t_run, timed_all=ts,
                       energy_J_140w=t_run * TDP_MAX, energy_J_80w=t_run * TDP_DEF,
                       is_baseline=(steps == cfg["base"]))
            out["configs"].append(rec)
            print(f"  steps={steps:5d}  K={K:.0e}  warmup {t_warm:6.2f}s  timed {t_run*1e3:8.1f} ms  "
                  f"E@140W {t_run*TDP_MAX:7.2f} J")

    (EXP / "runs" / "sampler_timing.json").write_text(json.dumps(out, indent=2))
    print(f"\nwrote {EXP/'runs'/'sampler_timing.json'}")


if __name__ == "__main__":
    main()
