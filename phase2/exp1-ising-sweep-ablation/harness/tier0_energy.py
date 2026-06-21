#!/usr/bin/env python3
"""TIER 0 (zero-compute) — energy arithmetic for the Ising sweep-budget ablation.

Discharges pre-commitment P0.1 / P0.2 / P0.3 *before any run*:
  P0.1  E linear in K:  std 2e4·3147·1.3 fJ = 81.8 nJ (matches rep3, std-only);
                        hard 4e4·3147·1.3 fJ = 163.6 nJ (NEW derivation, extends rep3's model).
  P0.2  Saving map:     cut factor c → std chip 81.8/c nJ, idealised GPU ~20/c mJ;
                        hard chip 163.6/c nJ, idealised GPU ~40/c mJ.
  P0.3  Ratio-invariance: chip + idealised-FLOP GPU are BOTH K-linear → their ratio is c-invariant;
                        measured GPU is NOT (overhead floor); chip is per-single-chain vs 512-chain GPU.

NO sampling, NO GPU — pure arithmetic. Reuses rep3's constants for cross-consistency.
PASS = all three derivations written and internally consistent (asserted here) before any run.
"""

# ----- constants (paper; identical to ../../replication/rep3-energy-audit/energy_audit.py) -----
E_CELL = 1.3e-15          # J per spin per Gibbs step (DTM arXiv:2510.23972 App. E; ±1 order)
N_ISING = 3147            # Ising spins for the spike (rep1: verified sequence-derived)
N_SAMPLES = 10            # annealing rungs (n_samples)

# baseline sweeps-per-rung (Table S5)  ->  total Gibbs sweeps K = n_samples * steps_per_sample
STD_STEPS_BASE = 2000     # std baseline  -> K = 2e4
HARD_STEPS_BASE = 4000    # hard baseline -> K = 4e4

# idealised-GPU (B-GPU.1), RTX 3090 (paper spec)
GPU_PEAK_FLOPS = 35.6e12  # FP32 peak
GPU_TDP_3090 = 350.0      # W
FLOPS_ISING_STD = 2.0e9   # paper Table S2 Ising FLOPs (std setting, K=2e4)


def fmt_J(x):
    for unit, scale in [("J", 1), ("mJ", 1e-3), ("uJ", 1e-6), ("nJ", 1e-9), ("pJ", 1e-12)]:
        if abs(x) >= scale:
            return f"{x/scale:.4g} {unit}"
    return f"{x:.3g} J"


def rel(a, b):
    return abs(a - b) / max(abs(a), abs(b))


print("=" * 74)
print("P0.1 — chip energy E = K·N·E_cell, linear in total sweeps K = n_samples·steps")
print("=" * 74)
K_std = N_SAMPLES * STD_STEPS_BASE     # 2e4
K_hard = N_SAMPLES * HARD_STEPS_BASE   # 4e4
e_std = K_std * N_ISING * E_CELL
e_hard = K_hard * N_ISING * E_CELL
print(f"  std :  K={K_std:.0e}  -> {K_std:.0e}·{N_ISING}·{E_CELL:.1e} J = {fmt_J(e_std)}   "
      f"(rep3/paper: 81.8 nJ)  {'OK' if rel(e_std, 81.8e-9) < 0.01 else 'MISMATCH'}")
print(f"  hard:  K={K_hard:.0e}  -> {K_hard:.0e}·{N_ISING}·{E_CELL:.1e} J = {fmt_J(e_hard)}   "
      f"(NEW: 2x std, K doubles)  {'OK' if rel(e_hard, 163.6e-9) < 0.01 else 'MISMATCH'}")
assert rel(e_std, 81.8e-9) < 0.01, "std chip energy != 81.8 nJ"
assert rel(e_hard, 163.6e-9) < 0.01, "hard chip energy != 163.6 nJ"
assert rel(e_hard, 2 * e_std) < 1e-9, "hard != 2x std (K-linearity broken)"

# idealised GPU (3090), std and hard
e_gpu_std = FLOPS_ISING_STD / GPU_PEAK_FLOPS * GPU_TDP_3090
e_gpu_hard = 2 * e_gpu_std   # hard doubles K -> doubles FLOPs (K-linear)
print(f"  idealised GPU (3090): std FLOPs {FLOPS_ISING_STD:.1e}/peak·TDP = {fmt_J(e_gpu_std)} "
      f"(paper ~20 mJ); hard = {fmt_J(e_gpu_hard)} (~40 mJ, 2x)")
assert rel(e_gpu_std, 19.7e-3) < 0.05, "idealised GPU std != ~19.7 mJ"

print("\n" + "=" * 74)
print("P0.2 — saving map: realized cut factor c (=base_steps/min_steps) -> energy at the floor")
print("=" * 74)
print(f"  {'c':>4s} | {'std chip':>11s} {'std GPU-id':>11s} | {'hard chip':>11s} {'hard GPU-id':>12s}")
print("  " + "-" * 60)
for c in (1, 2, 4, 8, 16):
    print(f"  {c:>4d} | {fmt_J(e_std/c):>11s} {fmt_J(e_gpu_std/c):>11s} | "
          f"{fmt_J(e_hard/c):>11s} {fmt_J(e_gpu_hard/c):>12s}")
print("  (formula: chip 81.8/c nJ std, 163.6/c nJ hard; idealised GPU 19.7/c mJ std, 39.3/c mJ hard)")
# spot-check the pre-commitment's quoted anchors at c=2
assert rel(e_std / 2, 40.9e-9) < 0.01 and rel(e_hard / 2, 81.8e-9) < 0.01

print("\n" + "=" * 74)
print("P0.3 — ratio-invariance & scope of the win")
print("=" * 74)
# chip / idealised-GPU ratio is identical at every c (both ~1/c) -> the ratio is c-invariant.
r1 = e_std / e_gpu_std
for c in (1, 2, 4, 8):
    rc = (e_std / c) / (e_gpu_std / c)
    assert rel(rc, r1) < 1e-9
print(f"  chip/idealised-GPU ratio (std) = {r1:.3e}x  -- IDENTICAL at c=1,2,4,8 (both K-linear). EXACT.")
print(f"  => a c-fold sweep cut multiplies BOTH chip and idealised-GPU energy by 1/c; their RATIO is")
print(f"     unchanged. The win is ABSOLUTE-energy only (extends the algorithmic factor), it does NOT")
print(f"     widen the chip-vs-GPU ratio.")
print(f"  measured GPU: NOT exactly 1/c — a fixed launch/host-overhead floor on these tiny kernels means")
print(f"     wall(c) > wall(base)/c, so do NOT extrapolate 648/c; re-benchmark each config (P2.3.ii).")
print(f"  normalisation: chip number is PER-SINGLE-CHAIN; GPU wall is for 512 chains in parallel — divide")
print(f"     /normalise before any chip-vs-GPU ratio claim.")

print("\n" + "=" * 74)
print("PASS — all three Tier-0 derivations written and internally consistent (assertions held).")
print("=" * 74)
