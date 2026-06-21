# rep1 — pipeline smoke + problem verification  (pre-commitment)

**Tier:** smoke (+ zero-compute checks). **Goal:** confirm all three methods run end-to-end on our box
and resolve the load-bearing structural facts *before* paper-scale runs.

## Predictions

- **P1 (N=3,147):** the code's spike sequence (`problem.SPIKE_PROTEIN_SEQ`, L=1273) yields
  **N = Σ max(K−1,0) = 3,147** Ising spins, avg ≈ 2.47/position — matching the paper. *(One upstream
  doc hand-estimates ~2,610; this prediction says the real computed N is 3,147.)*
- **P2 (sequence provenance):** `problem.py`'s spike (used by Potts/Ising) and the GA's hardcoded copy
  (`qodon/fast_ga/run_spike.py`) are checked for equality; any difference (e.g. the flagged `...PTN[V|F]TIS...`)
  is reported with position + effect on N. *(We do not assume they match.)*
- **P3 (pipeline):** Potts, Ising, and GA each run to completion on a **truncated sequence / few chains /
  few sweeps**, producing a `results.json` (Potts/Ising) and per-chain scores (GA), with no errors.

## Pass criteria

- P1: logged `n_total_spins == 3147` for the full spike → ledger item "N=3147" `[reproduced]`. If not,
  **surface the discrepancy** (likely a sequence-copy issue) and tag `[discrepant]`.
- P2: equality reported; if unequal, document the substitution(s) and which protein each method optimizes.
- P3: all three smoke runs exit 0 with sane outputs (finite energies, valid GC fraction).

## Method

- Zero-compute: `verify_problem.py` (computes N + K-distribution for both spike copies).
- Smoke: run each method's upstream pipeline at tiny scale (e.g. first ~60 aa, n_chains=8,
  Potts n_samples=10/steps=1, Ising n_samples=10/steps=20, GA pop=50/gen=50/chains=8), `--no_plot`,
  output into `runs/` (gitignored).
