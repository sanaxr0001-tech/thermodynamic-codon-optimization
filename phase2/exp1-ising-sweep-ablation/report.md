# EXP-ISING-SWEEP-ABLATION — report

**Verdict (2026-06-21):** the paper's hand-set Ising/DWE `steps_per_sample` is **~2× over-provisioned**
under both weight settings. **STD: STRONG PASS** — parity floor `steps_per_sample = 1000` (`c = 2.00×`),
holds on seed 42 **and** held-out {1, 7}. **HARD: ≥2× cut** — parity floor `steps_per_sample = 2000`
(`c = 2.00×`), holds on all three seeds. A `c`-fold per-chain cut takes the chip and idealised-GPU energy
to `1/c` **exactly** (K-linear); the **measured-GPU** cut is `~1.93×` (std) / `~1.94×` (hard) — slightly
sub-linear from a fixed launch/host overhead floor, as pre-committed.

> **Claim status — `conjectured` (measured, by analogy).** This is **NOT** an `ESS = γK/2` validation: the
> Ising run is simulated annealing → `argmin` (`upstream/ising/ising_main.py:175`,
> `ising_model.py:322` `n_samples=1`), with no averaging window for ESS to control. It is a **brute-force
> measured sweep-budget ablation** of the Ising/DWE path; the parent project's mixing/budget methodology transfers only
> by analogy ([`../../synthesis/codon-bridge.md`](../../synthesis/codon-bridge.md) candidate #1).
> A pass moves only the `conjectured`-tagged *measured* claim — never a `solid` one, and not the parent project's `Q`
> spine. All numbers below were **blind-recomputed** by three independent adversarial verifiers (bypassing
> `harness/summarize_sweep.py`); 0 fundamental issues, 3 minor nits folded in here.

Hardware: **NVIDIA RTX 4060 Laptop GPU** (JAX `cuda12`, `BACKEND: gpu` via the bundled-CUDA
`LD_LIBRARY_PATH` shim in `harness/gpu_env.sh`). Sampler runs on GPU; the **parity numbers are
backend/seed-deterministic** (the contemporaneous baselines reproduce rep2's CPU numbers to ±0.02).

---

## TIER 0 — zero-compute arithmetic (`harness/tier0_energy.py`)  *formula-confirmed*  ✓

- **P0.1** chip `E = K·N·E_cell`, K-linear: **std** `2e4·3147·1.3 fJ = 81.8 nJ` (= rep3, std-only audit);
  **hard** `4e4·3147·1.3 fJ = 163.6 nJ` — a **new derivation** extending rep3's model (rep3 audits std
  only, `../../replication/rep3-energy-audit/energy_audit.py:10`); `hard = 2× std` exactly.
- **P0.2** saving map (cut `c`): std chip `81.8/c nJ`, idealised GPU `19.7/c mJ`; hard chip `163.6/c nJ`,
  idealised GPU `39.3/c mJ`.
- **P0.3** ratio-invariance: chip/idealised-GPU ratio `4.161e-06` is **bit-identical at c = 1,2,4,8,16**
  (both pure K-linear) → a sweep cut is **absolute-energy only**, it does **not** widen the chip-vs-GPU
  ratio. Measured GPU is **not** `1/c` (overhead floor) → re-benchmark, never `648/c`.

All assertions pass (exit 0). Verifier re-derivation: `std = 81.822 nJ`, `hard = 163.644 nJ`,
`hard/std = 2.000000`.

## TIER 1 — smoke (CPU/GPU; std, 32 chains, seed 42)  *wiring*  ✓

Harness wiring confirmed across `steps ∈ {2000,1000,500,250,125}`: every run logs `3147 Ising spins`,
`final_energy_{mean,std,best}`, and the qodon `SeqScorer`. Energy-vs-sweeps is **monotone** (mean
243.3 → 246.7 as steps 2000 → 125). Not a parity gate (32 ≠ 512 chains). *(P1.1/P1.2 met; no NaN/inf,
no non-monotonicity, no HALT.)*

## TIER 2 — GPU full grid (512 chains; seeds 42 / 1 / 7; both settings)  *empirically measured*  ✓

**Contemporaneous, matched-seed baselines** (run in this harness at every seed — not cross-compared to
rep2; rep2 is the cross-check target only):

| setting | seed 42 | seed 1 | seed 7 | rep2 x-check |
|---|---|---|---|---|
| std (steps=2000)  | 243.015 ± 0.843 / 240.544 | 243.040 ± 0.861 / 240.740 | 243.001 ± 0.869 / 240.401 | 243.01 ± 0.84 / 240.54 |
| hard (steps=4000) | 452.831 ± 1.090 / 449.166 | 452.809 ± 1.144 / 449.574 | 452.885 ± 1.092 / 450.373 | 452.83 ± 1.09 / 449.17 |

Baselines reproduce rep2 to ±0.02 → internally consistent.

### P2.1 parity floor (primary) — mean within baseline σ **AND** best within ±0.5%, matched per-seed, all seeds

**STD** (baseline mean ≈ 243.0, σ ≈ 0.85):

| steps | Δmean (42 / 1 / 7) | Δbest% (42 / 1 / 7) | parity (all seeds) |
|---|---|---|---|
| 1500 | +0.37 / +0.31 / +0.27 | +0.16 / +0.08 / +0.10 | **PASS** |
| **1000 (FLOOR)** | +0.72 / +0.67 / +0.75 | +0.25 / +0.28 / +0.46 | **PASS** |
| 750 | +1.03 / +1.06 / +1.12 | +0.34 / +0.32 / +0.56 | FAIL (mean gate, all seeds) |
| 500 / 250 | +1.5… / +2.5… | … | FAIL |

→ **STD floor = steps 1000, `c = 2.00×`** (1500 also passes; 750 fails the mean gate on every seed).

**HARD** (baseline mean ≈ 452.8, σ ≈ 1.1):

| steps | Δmean (42 / 1 / 7) | Δbest% (42 / 1 / 7) | parity (all seeds) |
|---|---|---|---|
| 3000 | +0.22 / +0.25 / +0.17 | +0.29 / +0.15 / −0.23 | **PASS** |
| **2000 (FLOOR)** | +0.51 / +0.58 / +0.47 | +0.06 / +0.06 / −0.02 | **PASS** |
| 1000 | +1.23 / +1.27 / +1.21 | +0.37 / +0.26 / +0.17 | FAIL (mean gate, all seeds) |
| 500 | +2.2… | … | FAIL |

→ **HARD floor = steps 2000, `c = 2.00×`** (3000 also passes; 1000 fails). *Nit (verify:parity):* the
1000→2000 boundary is the **narrowest call** in the sweep — 1000 fails purely on the mean gate by a
~0.07–0.13 margin (Δmean 1.21–1.27 vs σ 1.09–1.14) while its best-criterion alone would pass; the
AND-conjunction correctly fails it, so floor = 2000 stands.

Degradation is **strictly monotone** in steps on both settings, per-seed and seed-averaged → the
pre-committed **hard-cliff guard is not triggered** (no metastable cliff to attribute).

### P2.2 SeqScorer cross-check (selected chain)

- **STD:** SeqScorer **== best optimization energy exactly** (all 18 std runs — it is the min-energy
  selected chain). At the floor it therefore **rises +0.25% / +0.28% / +0.46%** vs the per-seed baseline
  best — a **small but genuine regression**, "within tolerance" only because it *is* the P2.1 ±0.5%
  best-quantity (which it passes). *Surfaced explicitly (verify:discipline nit), not folded into P2.1.*
- **HARD:** SeqScorer ≠ best (GC-dominated, `w_GC = 2e4`). At the floor it is **flat**: +0.13% / −0.01% /
  −0.12% across seeds → no regression. P2.2 holds cleanly.

### P2.3 energy win (measured `harness/time_sampler` → `harness/time_all.sh`, re-benchmarked per config)

| axis | std base→floor (2000→1000) | hard base→floor (4000→2000) | cut |
|---|---|---|---|
| chip `K·N·E_cell` (model-audited) | 81.8 → 40.9 nJ | 163.6 → 81.8 nJ | **2.00× exact** |
| idealised GPU (FLOPs/peak·TDP, 3090) | 19.7 → 9.83 mJ | 39.3 → 19.7 mJ | **2.00× exact** |
| **measured GPU** (wall×140 W, RTX 4060) | 649.1 → 336.3 J | 1298.0 → 669.4 J | **1.93× / 1.94×** |

Measured wall is **sub-linear** in steps (std fit overhead intercept +0.149 s; measured/ideal rises 1.00→1.22
across the grid) → the pre-committed ban on `648/c` is **material**: naive `648/2 = 324.6 J` under-counts the
re-benchmarked `336.3 J` by 3.6%. std@2000 measured `4.637 s / 649 J` cross-checks rep3's `4.63 s / 648 J`.
*Nit (verify:energy):* the headline `c = 2.00×` is the **algorithmic/chip** cut (exact on the K-linear axes);
the realized **measured-GPU** cut at the floor is `~1.93×` — the 2.00× label must not be transferred to it.

---

## Verdict against "WHAT COUNTS AS BEATS THE PAPER"

- **STD — STRONG PASS.** P2.1 holds at `steps ≤ 1000` (`c = 2× ≥ 2`) on seed 42 **and** held-out {1, 7},
  and P2.2 holds (within the ±0.5% band). The hand-set 2000 is over-provisioned ~2×: a 2× per-chain sweep
  cut at the same parity band **halves** the Ising-std absolute energy on the K-linear axes (chip
  81.8→40.9 nJ; idealised GPU 19.7→9.83 mJ) and gives a measured 1.93× GPU-energy cut (649→336 J). This
  **extends the algorithmic factor**; it does **not** widen the chip-vs-GPU ratio (P0.3).
- **HARD — ≥2× cut** (not a "strong pass": that clause is std-specific to `≤1000`). Floor 2000, `c = 2.00×`,
  on all three seeds; chip 163.6→81.8 nJ, idealised GPU 39.3→19.7 mJ, measured 1.94× (1298→669 J).

**Tag:** `conjectured` (measured, by analogy) — a measured sweep-budget ablation, **not** an ESS
validation, **not** `solid`, **not** a `[reproduced]` upgrade of a paper claim. The paper never justifies
the 2000/4000 hand-set; this is the one genuine open lever the bridge surfaced, and it pays off ~2×.

## Reuse / cost ledger

- Reused: rep2 paper-exact flag sets (`run_all.sh`), rep3 energy model (`energy_audit.py`) + GPU timing
  method (`measure_gpu.py`). New code = thin sweep loop + per-config timer (no kernel change).
- Did **not** touch `../../upstream/` (third-party, GPL, gitignored). Run outputs in `runs/` (gitignored);
  harness in `harness/`. 33 grid runs (512 ch) + 11 timing configs + 5 smoke runs.
- Propagated to: `../../synthesis/claims-ledger.md` (Phase-2 row), `../../synthesis/codon-bridge.md`
  (candidate #1 result), `../../log.md`.
