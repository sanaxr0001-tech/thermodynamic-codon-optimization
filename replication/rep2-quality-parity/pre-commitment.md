# rep2 — quality parity = Table 2  (pre-commitment)

**Tier:** GPU (RTX 4060). **Goal:** reproduce Table 2 at paper-exact configs — all 3 methods × both
settings, 512 chains — and test the parity claim. Configs from Tables S4–S6; seed 42 (the code default).

## Exact configs (frozen before run)

**Potts** (`-m potts.main`), common: `--seq spike_protein --anneal --use_adaptive_gc_coeff --codon_freqs
ecoli --n_chains 512 --n_samples 10 --steps_per_sample 1 --gc_coeff_adapt_mult 1.0 --seed 42 --no_plot`
(→ T=10 annealing steps × 1 sweep = 10 total sweeps).
- **standard:** `--beta_min 0.3 --beta_max 100 --weight_usage 0.1 --weight_gc 1.0 --weight_repeat 0.1 --target_gc 0.5`
- **hard:** `… --weight_gc 2e4 --weight_repeat 0.2` (β unchanged 0.3→100 per Table S4).

**Ising** (`-m ising.ising_main`), common: `--seq spike_protein --use_adaptive_gc_coeff --codon_freqs
ecoli --n_chains 512 --n_samples 10 --n_const_P_steps 5 --gc_coeff_adapt_mult 0.9 --seed 42 --no_plot`.
- **standard:** `--steps_per_sample 2000 --beta_min 2.0 --beta_max 200 --P_min 2.0 --P_max 200 --weight_usage 0.1 --weight_gc 1.0 --weight_repeat 0.1 --target_gc 0.5` (→ 10×2000 = 2×10⁴ sweeps).
- **hard:** `--steps_per_sample 4000 --beta_min 0.5 --beta_max 150 --P_min 4.0 --P_max 150 --weight_gc 2e4 --weight_repeat 0.2` (→ 4×10⁴ sweeps).

**GA**: `python qodon/fast_ga/run_spike.py` — runs both settings (Fox + hard) with pop 200, 1000 gen, 10
elite + 2 lucky, mutation 0.003, 512 chains, seed 42; prints mean±std + best per setting.

Outputs → `runs/` (gitignored). Potts/Ising write `results.json` (`convergence.{final_energy_mean,
final_energy_std,best_energy}` = the per-chain final-energy mean/std/best = Table-2 quantity). GA prints
per-chain `best_per_chain` totals → mean/std/min.

## Paper targets (Table 2; mean ± std / best)

| | Potts | Ising | GA |
|---|---|---|---|
| standard | 234.6±0.2 / 234.0 | 243.0±0.8 / 240.5 | 234.8±0.4 / 233.9 |
| hard | 445.2±1.0 / 444.0 | 452.8±1.1 / 449.2 | 446.4±1.0 / 444.4 |

## Predictions & pass criteria

- **P1 (means):** each reproduced mean within **±5%** of the paper value (allowing RNG/hardware drift;
  seed matches but JAX-on-different-HW is not bit-identical). *empirically measured.*
- **P2 (best):** each reproduced best score within ±5%.
- **P3 (parity — the headline):** under **each** setting, the 3-method spread ≤ ~**4%** (Potts≈GA, Ising
  slightly higher). This is Claim A.3.
- **P4 (N):** the Ising run logs `n_total_spins` — record it (cross-check vs rep1).

**Verdict rule:** A.1/A.2 → `[reproduced]` iff P1∧P2 hold (cite this pre-commitment + report). A.3 →
`[reproduced]` iff P3 holds. Any cell outside ±5% but order-consistent → `[partial]` with the delta
explained (e.g. scoring-table source, weight scaling). A qualitative parity hold with quantitative drift
is still informative — surfaced, not forced.

## Caveats fixed in advance (from code map)

- The "score" is the per-chain optimization energy at the setting's weights (Potts/Ising `compute_energy`;
  GA `ScoringConfig` total). At standard weights this ≈ the qodon `SeqScorer`; at hard weights the GC term
  (w_GC=2e4) dominates → the ~445 magnitude. We additionally log the Fox-weight `SeqScorer` score for the
  best chain as a cross-reference.
- Potts/Ising use `problem.py`'s spike; GA uses its own copy. If rep1 shows they differ, note that the
  methods optimize slightly different proteins (bounded effect).
