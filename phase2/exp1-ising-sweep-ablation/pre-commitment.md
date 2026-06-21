# EXP-ISING-SWEEP-ABLATION — minimal Ising/DWE sweeps for Table-2 parity (pre-commitment)

> Phase-2 experiment #1. Selected from [`../../synthesis/codon-wiki-bridge.md`](../../synthesis/codon-wiki-bridge.md)
> (candidate #1, recast). Filed **before** any run, per the sub-project experiment convention.

Tier order: zero-compute (arithmetic) → smoke (CPU) → GPU (512-chain).
Goal: measure whether the paper's hand-set Ising `steps_per_sample` (2000 std / 4000 hard) is
over-provisioned — find the MINIMUM per-step sweep count that still reaches the contemporaneous-baseline
final-energy parity band — and convert any verified per-chain sweep cut into an absolute energy/FLOP saving.

## HONESTY PREAMBLE (claim discipline)

This is **NOT** an `ESS=γK/2` prediction. The Ising run is simulated annealing toward an argmin
(`best_chain=argmin(final_energies)`, `../../upstream/ising/ising_main.py:175`;
`SamplingSchedule(... n_samples=1 ...)`, `../../upstream/ising/ising_model.py:322`) — no averaging window,
no estimator whose variance ESS controls. The wiki mixing/budget machinery transfers to codon **only by
analogy** ([`../../synthesis/codon-wiki-bridge.md`](../../synthesis/codon-wiki-bridge.md)). So
`wiki_quantity` = relaxation/burn-in adequacy (analogy), `correlation_type` = analogy, claim-status =
`conjectured`. A pass moves only a **conjectured-tagged measured** claim, never a `solid` one.

## CODON INSTANCE (frozen, paper-exact, from rep2)

- SARS-CoV-2 spike, L=1273 (`--seq spike_protein`); host *E. coli* K-12; N=3147 Ising spins (verify in log).
- Sampler: `ising.ising_main`, 4-color block Gibbs, 512 chains, seed 42, `--codon_freqs ecoli`,
  `--use_adaptive_gc_coeff --gc_coeff_adapt_mult 0.9 --n_const_P_steps 5 --no_plot`.
- **std:** `--n_samples 10 --beta_min 2.0 --beta_max 200 --P_min 2.0 --P_max 200 --weight_usage 0.1
  --weight_gc 1.0 --weight_repeat 0.1 --target_gc 0.5`, baseline `--steps_per_sample 2000` (=2e4 sweeps).
- **hard:** `--weight_gc 2e4 --weight_repeat 0.2 --beta_min 0.5 --beta_max 150 --P_min 4.0 --P_max 150`,
  baseline `--steps_per_sample 4000` (=4e4 sweeps).

## BASELINE (re-run CONTEMPORANEOUSLY in THIS harness, both settings — do not cross-compare to a separate run)

Run `--steps_per_sample 2000` (std) / `4000` (hard) in the same harness/env as the sweep, so the parity
band is internally consistent (controls for harness/JIT/driver drift). **Matched-seed requirement:** run
the baseline at **every evaluated seed** (42 for discovery, plus held-out 1 and 7), so each candidate is
judged per-seed against a baseline at the *same* seed — not against a single-seed or rep2 number. rep2 is
the **cross-check target only**: Ising std 243.01 ± 0.84 / best 240.54 at 2e4; Ising hard 452.83 ± 1.09 /
best 449.17 at 4e4. The **contemporaneous baseline's** per-chain final-energy mean/best (not rep2's) define
the parity targets.

## METRIC

- **Primary:** per-chain final optimization-energy MEAN over 512 chains — the Table-2 quantity.
- **Secondary diagnostics** (logged every run): best (argmin) energy, GC fraction, adaptive-λ statistics.
- **SeqScorer:** a SELECTED-CHAIN secondary cross-check only (computed for the best chain), with SEPARATE
  std vs hard expectations — hard energy is GC-dominated (`w_GC=2e4`), so its SeqScorer relates differently
  to the optimization energy than std (rep2). **Not** the primary parity gate.
- **Energy axis:** `E = K·N·E_cell`, `K = n_samples·steps_per_sample` — chip via
  `../../replication/rep3-energy-audit/energy_audit.py` (per-single-chain, model-audited); idealised GPU
  via FLOPs/peak·TDP (K-linear); measured GPU via wall·TDP
  (`../../replication/rep3-energy-audit/measure_gpu.py`) — **re-benchmarked per config, never extrapolated
  as `wall_baseline/c`**.

## TIER 0 — zero-compute (arithmetic; free)

- **P0.1** Re-derive `E` linear in `K`: **std** 2e4·3147·1.3fJ = 81.8 nJ (matches rep3, which audits std
  only, `../../replication/rep3-energy-audit/energy_audit.py:10`); **hard** 4e4·3147·1.3fJ = 163.6 nJ (a
  **new derivation** extending the same model — *not* in rep3).
- **P0.2** Saving map: cut factor `c` → **std** chip 81.8/c nJ, idealised GPU ~20/c mJ; **hard** chip
  163.6/c nJ, idealised GPU **~40/c mJ** (K=4e4, double std).
- **P0.3** Ratio-invariance: EXACT for chip + idealised-FLOP GPU (both K-linear) → that ratio UNCHANGED by
  `c`; NOT exact for measured GPU (overhead floor), and chip is per-single-chain vs 512-chain GPU
  (normalize before any ratio claim). Win is absolute-energy only (extends the 4,600× algorithmic factor;
  does not widen the ratio).
- **PASS** = all three derivations written and internally consistent before any run.

## TIER 1 — smoke (CPU; minutes)

- std, `--n_chains 32 --seed 42`, sweep `--steps_per_sample` in {2000, 1000, 500, 250, 125}.
- **P1.1** Energy-vs-sweeps curve: log mean final energy across the sweep grid. SA outcomes **need not be
  monotone** in sweep count — record any non-monotonicity or low-sweep divergence as a **diagnostic for
  follow-up**, do **not** auto-HALT on it and do **not** attribute a cause from this run alone (HALT only on
  a clearly broken run: NaN/inf or no convergence output).
- **P1.2** Harness wiring: each run logs `n_total_spins=3147` + `final_energy_{mean,std,best}`; SeqScorer
  captured.

## TIER 2 — GPU (full; tens of min — rep3: Ising 2e4 sweeps ≈ 4.6 s/setting)

- paper-exact, `--n_chains 512`, BOTH settings; sweep `--steps_per_sample`:
  std {2000(base), 1500, 1000, 750, 500, 250}; hard {4000(base), 3000, 2000, 1000, 500}.
- **SEED DISCIPLINE:** use `--seed 42` for THRESHOLD DISCOVERY only; the selected minimum must then PASS on
  HELD-OUT seeds {1, 7} (**required, not optional**) before any "no quality cost" / strong-pass claim.
- **P2.1 (parity floor — headline):** smallest `steps_per_sample` whose per-chain MEAN is within the
  contemporaneous baseline's std (≈ std ±0.84 / hard ±1.09) AND best within ±0.5% of baseline best, on seed
  42 AND held-out seeds {1, 7}.
- **P2.2 (SeqScorer cross-check):** at that minimum, the selected-chain SeqScorer does not regress vs the
  contemporaneous baseline (separate std / hard expectations).
- **P2.3 (energy win):** report realized cut factor `c` with (i) chip + idealised GPU per setting (std
  81.8/c nJ, ~20/c mJ; hard 163.6/c nJ, ~40/c mJ — K-linear, model/arithmetic); (ii) MEASURED GPU wall·TDP
  **re-benchmarked at each config** (not 648/c); (iii) any chip-vs-GPU ratio claim only after normalizing
  per-single-chain chip to 512-chain GPU timing.

## WHAT COUNTS AS "BEATS THE PAPER"

- **Strong pass:** P2.1 holds at `steps_per_sample ≤ 1000` std (`c ≥ 2×`) ON seed 42 AND held-out {1, 7},
  AND P2.2 holds → hand-set 2000 is over-provisioned; ≥2× per-chain cut at the SAME parity band halves
  Ising absolute energy at NO quality cost. Chip (model-audited) + idealised-GPU win are K-linear; the
  measured-GPU win is whatever the re-benchmark shows (overhead floor may shrink it). Extends the
  algorithmic factor; does NOT widen the chip-vs-GPU ratio. Tag `conjectured`-measured (analogy); cite this
  P2.1 criterion + report.
- **Weak pass:** P2.1 holds only for `c < 2×` — log the absolute trim, no headline claim.
- **Refuted (bounded):** **no tested lower configuration passed** P2.1 — i.e. mean/best degrade outside the
  contemporaneous-baseline band for every tested `steps_per_sample < 2000`. SA is not guaranteed monotone in
  sweeps and only a grid was tested, so this bounds the **tested grid**, not the budget in general; report it
  as a useful negative consistent with the paper's hand-set budget. Surface it, do not bury it.
- **Hard-cliff guard:** record a sharp energy cliff in the hard setting as a **diagnostic** (candidate
  causes: annealing schedule, adaptive-GC controller [Supp Note 4], RNG); attribute a cause only via a
  follow-up control, not from this run. Do not pre-label it metastable trapping or controller instability.

## REUSE / COST LEDGER

- Reuses: `../../replication/rep2-quality-parity/summarize.py`;
  `../../replication/rep3-energy-audit/energy_audit.py` (chip) + `measure_gpu.py` (real GPU). New code = a
  thin sweep loop over `--steps_per_sample` (no kernel change).
- Does NOT touch `../../upstream/` (third-party, GPL, gitignored). Append verdict to `../../log.md` +
  `../../synthesis/claims-ledger.md` after the run.
