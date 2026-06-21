#!/usr/bin/env python3
"""rep3 part 2 — measure JIT-compiled wall-clock for Potts + Ising on THIS machine's device.

Mirrors the upstream mains' construction exactly (paper standard-weight configs, 512 chains), times a
warmup (compile+run) then a cached run with block_until_ready. GA wall-clock comes from run_spike.py's
own printed timing (rep2). Energy = wall × TDP(card); record the card + TDP separately (nvidia-smi).
"""
import argparse
import pathlib
import sys
import time

UP = pathlib.Path(__file__).resolve().parents[2] / "upstream"
sys.path.insert(0, str(UP))

import jax  # noqa: E402
import jax.numpy as jnp  # noqa: E402
import numpy as np  # noqa: E402

from problem import SPIKE_PROTEIN_SEQ, create_metrics_fn, compute_unary_biases  # noqa: E402
from script_utils import create_problem_from_args  # noqa: E402
from potts.model import run_annealing  # noqa: E402
from ising.ising_model import run_ising_annealing  # noqa: E402

print("JAX devices:", jax.devices())

SEQ = SPIKE_PROTEIN_SEQ.replace(" ", "").upper()


def args(**kw):
    d = dict(seq=SEQ, weight_usage=0.1, weight_repeat=0.1, target_gc=0.5, weight_gc=1.0, codon_freqs="ecoli")
    d.update(kw)
    return argparse.Namespace(**d)


def timeit(fn):
    # warmup (compile + run)
    t0 = time.time()
    r = fn(); jax.block_until_ready(r)
    t_warm = time.time() - t0
    # timed (cache hot)
    t0 = time.time()
    r = fn(); jax.block_until_ready(r)
    t_run = time.time() - t0
    return t_warm, t_run


# ---- Potts (standard, 10 sweeps) ----
prob_p = create_problem_from_args(args())
key = jax.random.key(42)
betas_p = jnp.logspace(jnp.log10(0.3), jnp.log10(100.0), 10)
mfn_p = create_metrics_fn(prob_p)

def potts():
    fs, st, mr = run_annealing(prob_p, key, n_chains=512, steps_per_beta=1, betas=betas_p,
                               gc_coeff_adapt_mult=jnp.array(1.0), only_return_final=True, metrics=mfn_p)
    return fs

tw, tr = timeit(potts)
print(f"POTTS  (512ch, 10 sweeps):  warmup {tw:.3f}s  timed {tr*1e3:.2f} ms")

# ---- Ising (standard, 2e4 sweeps) ----
prob_i = create_problem_from_args(args())
_, Ks = compute_unary_biases(prob_i)
N = sum(max(int(k) - 1, 0) for k in Ks)
print(f"ISING N_spins = {N}  (paper 3147)")
betas_i = jnp.logspace(jnp.log10(2.0), jnp.log10(200.0), 10)
n_const = 5
Ps = jnp.concatenate([jnp.full(n_const, 2.0), jnp.logspace(jnp.log10(2.0), jnp.log10(200.0), 10 - n_const)])
mfn_i = create_metrics_fn(prob_i)

def ising():
    fs, st, mr = run_ising_annealing(prob_i, key, n_chains=512, steps_per_beta=2000, betas=betas_i, Ps=Ps,
                                     gc_coeff_adapt_mult=jnp.array(0.9), only_return_final=True, metrics=mfn_i)
    return fs

tw, tr = timeit(ising)
print(f"ISING  (512ch, 2e4 sweeps): warmup {tw:.3f}s  timed {tr*1e3:.2f} ms")
print("\nGA wall-clock: read from rep2 runs/ga.log ('Second run (JIT cached)').")
print("Energy = wall × TDP(card). Record card+TDP via: nvidia-smi --query-gpu=name,power.max_limit --format=csv")
