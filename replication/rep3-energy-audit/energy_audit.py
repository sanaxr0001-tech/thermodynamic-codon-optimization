#!/usr/bin/env python3
"""rep3 (zero-compute) — independent re-derivation of the paper's energy tables.

Reproduces Table 3 / S2 / S3 of arXiv:2606.17327 from first principles and checks internal
consistency, then reconciles the upstream `qodon/fast_ga/energy_comparison.py` hardcoded figures.
NO sampling, NO GPU — pure arithmetic. The *measured* GPU wall-clock on our RTX is a separate step
(measure_gpu.py) appended to report.md.
"""

# ----- constants (paper, standard/Fox setting) -----
E_CELL = 1.3e-15          # J per spin per Gibbs step (DTM App. E; validated ±1 order)
N_ISING = 3147            # Ising spins for the spike (paper)
L = 1273                  # amino acids
K_ISING_STD = 2e4         # Gibbs sweeps, Ising standard
K_POTTS_SWEEPS = 10       # Gibbs sweeps, Potts
POTTS_CHIP_PER_SWEEP = 0.084e-9   # J per sweep, projected p-dit chip (paper)

# RTX 3090 spec (paper)
GPU_PEAK_FLOPS = 35.6e12  # FP32 peak
GPU_TDP = 350.0           # W

# paper's FLOP estimates (Table S2)
FLOPS_POTTS = 1.3e6
FLOPS_ISING = 2.0e9
FLOPS_GA = 6.0e9

# paper's measured wall-times (Table S3), seconds
WALL_POTTS = 0.7e-3
WALL_ISING = 240e-3       # NOTE: paper estimated this by scaling from an RTX-4080-Laptop measurement
WALL_GA = 60e-3


def approx(a, b, tol=0.20):
    """within tol relative (order-of-magnitude-ish agreement)."""
    return abs(a - b) <= tol * max(abs(a), abs(b))


def fmt_J(x):
    for unit, scale in [("J", 1), ("mJ", 1e-3), ("µJ", 1e-6), ("nJ", 1e-9), ("pJ", 1e-12)]:
        if abs(x) >= scale:
            return f"{x/scale:.3g} {unit}"
    return f"{x:.3g} J"


print("=" * 70)
print("TSU energy model (B-TSU) — E = K·N·E_cell")
print("=" * 70)
e_ising_tsu = K_ISING_STD * N_ISING * E_CELL
print(f"  Ising chip:  {K_ISING_STD:.0e} × {N_ISING} × {E_CELL:.1e} J = {fmt_J(e_ising_tsu)}   (paper: 82 nJ)  "
      f"{'OK' if approx(e_ising_tsu, 82e-9) else 'MISMATCH'}")
e_potts_tsu = K_POTTS_SWEEPS * POTTS_CHIP_PER_SWEEP
print(f"  Potts chip:  10 × 0.084 nJ/sweep = {fmt_J(e_potts_tsu)}   (paper: 0.84 nJ)  "
      f"{'OK' if approx(e_potts_tsu, 0.84e-9) else 'MISMATCH'}")
print("  → B-TSU is a MODEL estimate (E_cell from DTM arXiv:2510.23972 App. E); no TSU to measure here.")

print("\n" + "=" * 70)
print("GPU idealised (B-GPU.1) — E = FLOPs / peak × TDP   (RTX 3090)")
print("=" * 70)
for name, flops, paper in [("Potts", FLOPS_POTTS, 13e-6), ("Ising", FLOPS_ISING, 20e-3), ("GA", FLOPS_GA, 59e-3)]:
    e = flops / GPU_PEAK_FLOPS * GPU_TDP
    print(f"  {name:5s}: {flops:.1e} FLOPs → {fmt_J(e):>9s}   (paper: {fmt_J(paper)})  "
          f"{'OK' if approx(e, paper) else 'MISMATCH'}")

print("\n" + "=" * 70)
print("GPU measured (B-GPU.2) — E = wall × TDP   (paper's RTX-3090/4080-laptop numbers)")
print("=" * 70)
for name, wall, paper in [("Potts", WALL_POTTS, 245e-3), ("Ising", WALL_ISING, 84.0), ("GA", WALL_GA, 21.0)]:
    e = wall * GPU_TDP
    print(f"  {name:5s}: {wall*1e3:.3g} ms × 350 W = {fmt_J(e):>8s}   (paper: {fmt_J(paper)})  "
          f"{'OK' if approx(e, paper) else 'MISMATCH'}")

print("\n" + "=" * 70)
print("Ratios v. Ising chip (82 nJ) — reproduces Table 3 ratio column")
print("=" * 70)
ref = e_ising_tsu
for name, e in [("Potts chip", e_potts_tsu), ("GPU Potts ideal", FLOPS_POTTS/GPU_PEAK_FLOPS*GPU_TDP),
                ("GPU Ising ideal", FLOPS_ISING/GPU_PEAK_FLOPS*GPU_TDP), ("GPU GA ideal", FLOPS_GA/GPU_PEAK_FLOPS*GPU_TDP),
                ("GPU Potts meas", WALL_POTTS*GPU_TDP), ("GPU Ising meas", WALL_ISING*GPU_TDP),
                ("GPU GA meas", WALL_GA*GPU_TDP)]:
    print(f"  {name:18s}: {e/ref:.2e}×")

print("\n" + "=" * 70)
print("Reconcile upstream qodon/fast_ga/energy_comparison.py")
print("=" * 70)
# code: potts_chip_energy = 10 * 256 * 1e-10  J  (10 sweeps × 256 chains × 1e-10 J/sweep)
code_potts_allchains = 10 * 256 * 1e-10
code_potts_perchain = 10 * 1e-10
print(f"  code potts_chip_energy = 10·256·1e-10 = {fmt_J(code_potts_allchains)}  (ALL 256 chains)")
print(f"  → per single chain    = 10·1e-10     = {fmt_J(code_potts_perchain)}  vs paper 0.84 nJ (per-chain)")
print(f"  Reconciliation: code uses 0.1 nJ/sweep (≈ paper's 0.084) and multiplies by n_chains(256);")
print(f"  the paper's Table 3 is PER single-chain run → divide by n_chains. Order-of-magnitude consistent.")
# code FLOP/position = 12*max_codons+1 = 73 vs paper ~100
print(f"  code Potts FLOPs/position = 12·6+1 = 73  vs paper '~100/position' (same order).")

print("\nDONE — internal arithmetic of Table 3 / S2 / S3 reproduced. Measured-on-our-RTX numbers: see measure_gpu.py.")
