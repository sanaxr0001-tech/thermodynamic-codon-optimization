# rep4 — adaptive-GC controller stability  (report)

**Status:** P1 ✓, P2 ✓, P3 ✓ — **GC-stability `[reproduced]`** (near-exact).

Method: the paper's own closed-loop model (Eqs S35–S39) with the sampler at equilibrium, evaluated on the
**real** per-position codon GC response (ecoli rarity + GC counts of the actual spike; independent-position
Gibbs softmax — the exact exponential-family object the paper linearises into χ). Direct rule λ=λ_true(ρ_t)
vs the adaptive clamped-integral rule; T=25 annealing steps, β 0.3→100, w_GC=1e5 (Fig S1 stress setting).

## Results vs paper (Fig S1 / Supp Note 4)

| Quantity | rep4 | paper |
|----------|------|-------|
| **Direct** flip rate | **1.00** | 1.00 |
| **Direct** ρ 2-cycle | **{0.273, 0.638}** | {0.27, 0.64} |
| **Direct** λ 2-cycle | **{−7.25, +11.91}** | {−7.3, +11.9} |
| **Direct** \|ρ−0.5\| (last 3rd) | **0.188** | ≈0.19 |
| **Direct** amplitude (saturated) | **0.182** | ≈0.18 |
| **Adaptive** final ρ | **0.501** | ≈0.5 |
| **Adaptive** final λ | **−0.016** | ≈−0.05 |
| **Adaptive** \|ρ−0.5\| | **0.0043** | ≈0.005 |
| Threshold | transition at **k≈1** (between k=0.93 and k=2.94; w_GC≈1910) | k≈1 (between w_GC=1e3, 3e3) |

*empirically measured (deterministic given the codon tables).* The direct rule's self-consistent
period-2 cycle (each step's λ_true drives the sampler to the other state) and the integral rule's
w_GC-independent stability (clamp prevents overshoot past λ_true) both reproduce.

## Verdict

The secondary claim — **direct GC rule unstable above k≈1; adaptive clamped-integral rule stable** — is
reproduced quantitatively (cycle values, flip rate, amplitude, threshold all match). → ledger
**GC-stability `[reproduced]`**. Plot: `runs/gc_stability.png`.

*Scope note:* this validates the host-controller dynamics with the sampler at equilibrium (the paper's own
regime). A full finite-sweep Gibbs-sampler run would add sampling noise but not change the
stable-vs-period-2 dichotomy, which is set by the closed-loop gain kχ.
