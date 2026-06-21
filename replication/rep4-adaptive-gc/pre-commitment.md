# rep4 — adaptive-GC controller stability = Fig S1 / Supp Note 4  (pre-commitment)

**Tier:** CPU/GPU small. **Goal:** test the secondary claim — the *direct* rule λ=λ_true(ρ_t) is
unstable (period-2 limit cycle) above feedback gain k=2w_GC/(3L)≈1, while the *integral* (adaptive)
clamped rule is stable.

## Approach (faithful, host-loop level)

The claim is about the **host-side controller** closed by the sampler — exactly the swappable piece. We
reconstruct the annealing host loop in `harness/` (reusing the upstream per-step Gibbs sampler unchanged),
with a selectable λ-update:
- **adaptive:** the upstream `problem.adapt_gc_coeff` (clamped integral rule) — also directly runnable via
  the stock sampler (`--use_adaptive_gc_coeff`) as an independent confirmation of the *stable* branch.
- **direct:** λ_t = λ_true(ρ_t) = −2 w_GC (ρ_t − ρ_T)/(3L) each step (no integral, no clamp).

Config mirrors Fig S1: spike protein, **hard weights (w_GC=1e5, w_f=0.1, w_R=0.2)**, ~25 annealing steps,
~15 Gibbs sweeps/step, ~16–32 chains, seed 42. Also sweep w_GC ∈ {1e2…1e5} to locate the k≈1 threshold,
using the **real** per-position GC susceptibility χ(β)=(β/3L)Σ Var_p(g) from the ecoli codon table.

## Predictions & pass criteria

- **P1 (direct unstable):** under hard weights the direct rule enters a period-2 cycle with ρ alternating
  between roughly {~0.27, ~0.64} and λ between roughly {~+12, ~−7}; |ρ−ρ_T| over the last third ≫ that of
  the adaptive rule.
- **P2 (adaptive stable):** the adaptive rule settles ρ→≈0.5 (|ρ−ρ_T|≲0.02), λ small.
- **P3 (threshold):** the direct-rule oscillation amplitude transitions sharply near k=2w_GC/(3L)≈1
  (between w_GC≈1e3 and 3e3), saturating ~0.18 above.

**Pass:** P1∧P2 reproduced qualitatively (the contrast), and P3's transition near k≈1 located. → ledger
GC-stability `[reproduced]`. Exact cycle values may differ (sampler/HW); the qualitative period-2-vs-stable
contrast and the k≈1 threshold are the bar.

Outputs: `gc_stability.json` + a Fig-S1-style 4-panel `gc_stability.png` in `runs/`.
