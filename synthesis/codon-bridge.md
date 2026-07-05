# Codon ↔ methodology bridge — Phase-2 correlation analysis

**Status: STARTED (2026-06-21).** Phase 1 (replication) is filed (`claims-ledger.md`: the paper
reproduces). This file answers the Phase-2 question — *is there a correlation between the parent project's
methodology and the codon paper's algorithm such that a Gibbs-family algorithm change reaches the same
quality at lower energy than the paper claims?* — and ranks the one experiment worth running.

**One-way discipline.** This file references the parent project's synthesis and experiments notes
(downstream → upstream) and this sub-project's `../replication/` & `../phase2/`. **No parent-project root file
references this child** (same discipline the parent project keeps toward its own parents). *(Post-extraction
2026-07-05: this project is now a standalone repo, so the `../../` parent-project links below are **external
provenance citations**, not navigable paths — see the parent methodology project.)*

**Method/provenance.** Built from a 22-agent analysis (parallel extraction of the codon paper math, the
codon *code* ground-truth, the parent project's methodology, and the parent project's *experiment* findings → an 8-candidate
correlation map → two adversarial lenses per candidate [is the correlation real? is there real headroom
on *this* problem?] → ranking). Every candidate was then re-checked against source files; the killer
facts below carry verified locators.

---

## Bottom line

**No literal/predictive methodology→codon bridge survives; one narrow, independent, empirical absolute-energy
ablation does.** Of the 8 Gibbs-family candidates, **none is currently supported as a predictive codon
bridge** — each was refuted, or is deferred/untested-on-codon, on ≥1 adversarial lens. The surviving lever
is **not itself a parent-project-methodology prediction** — it is a brute-force sweep-budget ablation of the Ising/DWE
path, which emerged from the demolition of candidate #1. Three structural facts kill the headline hope:

1. **Category error.** The parent project's `Q`/ESS/`γ` apparatus is about *estimation* (variance of a window-`K`
   time-average) and *training* (a gradient SNR). The codon Ising/DWE run is **simulated annealing toward
   an argmin**: `SamplingSchedule(... n_samples=1 ...)` (`../upstream/ising/ising_model.py:322`), best chain
   = `argmin(final_energies)` (`../upstream/ising/ising_main.py:173-175`). The reported quality is the
   per-chain final **optimization energy** at the setting weights (= the paper's Table-2 number;
   `../replication/rep2-quality-parity/report.md:17-21`), with the qodon `SeqScorer` an additional
   selected-best-chain cross-check (coincident at std, divergent at hard). There is no averaging window, no
   estimator whose variance ESS controls, and no training
   gradient. So `ESS=γK/2` and the `Q` spine transfer **only by analogy** — exactly what this file's
   Framing section already held ("budget-vs-gap, not a literal `Q`"). The *mixing/gap/barrier* machinery
   (`γ=1−σ₂`, `τ_int`, Cheeger `γ≤2Φ`, Eyring–Kramers) transfers **only per frozen (β,P,λ) rung**, subject
   to a reversibility check: the full run is **time-inhomogeneous** (β/P ramp per rung, Table S5) with a
   **state-dependent adaptive-GC coefficient** between rungs (`ising_model.py:318-322`), so it is **not** a
   single reversible Gibbs kernel.

2. **Ratio-invariance.** Codon energy `E = K·N·E_cell` is **linear in sweeps `K`**
   (the paper's supplement, arXiv:2606.17327, `eq:ising-energy`), and *idealised* GPU FLOPs are linear in `K` too. A `K`-reducing
   change divides **both** the chip and idealised-GPU energy by the same factor → the chip-vs-GPU
   **10⁵–10⁹× ratio is `K`-invariant** (exact for the chip + idealised-FLOP models; the *measured* GPU
   carries a non-`K`-linear overhead floor — see Both-targets (b)). That ratio is set by per-step hardware
   constants (`E_cell ≈ 1.3 fJ/spin/step` vs FLOPs/peak·TDP) × the ~4,600× idealised GA-vs-Potts FLOP
   ratio (6×10⁹/1.3×10⁶, Table S2 (the paper's supplement, arXiv:2606.17327))
   — none of which any Gibbs-family change touches. **Every win here is
   absolute-energy, never ratio.**

3. **The headroom is all on the Ising path.** Potts `steps_per_sample` is already 1 (`n_samples=10`,
   std==hard; `../upstream/potts/main.py:88-96`, Table S4) — no *per-rung sweep* to cut; only the rung
   count could be reallocated, a marginal lever at 0.84 nJ. The Ising/DWE path runs a **hand-set** 2000
   (std) / 4000 (hard) sweeps **per annealing step** (Table S5), which the paper never justifies. That is
   the only place a sweep cut can buy meaningful energy.

**The surviving, usable result:** *is the Ising/DWE 2000/4000-sweeps-per-step budget over-provisioned
relative to an in-harness parity band (rep2 as cross-check)?* Energy is exactly linear in it, so if it is,
a **measured** per-chain sweep cut is a real, immediate, GPU-measured absolute energy/FLOP reduction at
zero quality cost (and a proportional model-audited chip reduction). Answered by **measurement (a
brute-force ablation), not by the parent project's formula** — see `../phase2/exp1-ising-sweep-ablation/`.

> **ANSWERED — YES, ~2× over-provisioned** (exp1, 2026-06-21; `conjectured`-measured, blind-verified).
> Parity floor (per-chain final-energy mean within baseline σ AND best within ±0.5%, matched-seed, on 42 +
> held-out {1,7}): **std `steps=1000` / hard `steps=2000`, `c = 2.00×`** both settings. **STD = STRONG
> PASS** (P2.1 `≤1000` + P2.2); **HARD = ≥2× cut**. Monotone degradation, no cliff. Energy at the floor:
> chip 81.8→40.9 nJ (std) / 163.6→81.8 nJ (hard) and idealised GPU 19.7→9.83 / 39.3→19.7 mJ — **2.00×
> exact** (K-linear); **measured GPU 1.93× / 1.94×** (649→336 J / 1298→669 J; overhead floor, re-benchmarked
> per config, *not* `648/c`). Extends the algorithmic factor; ratio-invariant (does not widen chip-vs-GPU).

---

## Framing (what bridges literally per-rung, what only by analogy)

The codon problem shares the parent project's **substrate** — block-Gibbs on a sparse Ising/Potts graph, simulated
annealing, mixing — but it is **optimization/sampling at fixed weights**, not EBM/DTM **training**. So:
- **Mixing / spectral-gap / barrier machinery transfers literally _per frozen rung_** (each (β,P,λ) rung
  is a Gibbs kernel; the full schedule is time-inhomogeneous + state-dependent, so gap/conductance language
  is per-rung and needs a reversibility check).
- **The `Q` "trainability" spine transfers only by analogy** (`Q` is a gradient-SNR/training quantity;
  codon opt has no training gradient — `g`, the data-phase minus model-phase, is never computed). The
  analogy is budget-vs-gap, not a literal `Q`. The gradient-specific `C*(O)` projection does **not**
  transfer (no gradient observable to project onto — so the single-`γ` *gradient* form is moot for codon).
  But this does **not** make the bare `γ=1−σ₂` automatically predictive: the optimization metric (final
  energy/score) is itself an observable, and per exp1 (`../../experiments/exp1-exact-diag/`) an observable
  can be **orthogonal to the slowest mode** — so the bare gap is a *conservative mixing bound*, not
  necessarily the convergence rate of the energy/score. Which mode the codon energy observable overlaps is
  **unmeasured**; treat any `γ`-based rate for codon as a bound to be checked, not a prediction.

---

## The 8-candidate correlation map (none currently supported as a predictive codon bridge)

Scoped **hypotheses**, graded no stronger than their evidence — each is refuted, deferred, or
untested-on-codon. "Claimed → corrected" shows the over-claim the adversarial pass caught. The lone
empirical residue (the ablation) is split out below; it is **not** a surviving bridge.

| # | Candidate | Parent-project quantity | Claimed → corrected | Killer fact (verified) |
|---|-----------|---------------|---------------------|------------------------|
| 1 | **ising-sweep-ablation** | ESS | literal/solid → **analogy/conjectured** | Category error: Ising is SA→argmin (`ising_model.py:322` `n_samples=1`; `ising_main.py:175` argmin) — no averaging window for ESS. **BUT** salvageable residue = brute-force sweep cut → **top pick** (recast as a *measured ablation*, not an ESS prediction). **RUN → exp1 (2026-06-21): ~2× over-provisioned, parity floor 1000 std / 2000 hard, `c=2.00×` all seeds; STD strong pass, HARD ≥2× cut; chip/idealised-GPU halve (exact), measured GPU 1.93×/1.94×.** |
| 2 | budget-three-factor | budget-starvation | literal/solid → analogy/conjectured | Same category error: `n_samples=10` are *changing-target annealing rungs*, not geometric burn-in. **Fold into #1** as a per-rung allocation axis. |
| 3 | schedule-gap-tuned | schedule | literal/conjectured → analogy | "Schedule" is not a parent-project object; cited `../../experiments/exp18-pt-replica-feasibility/`,`exp19-hotter-top-first/` are PT-ladder placement (don't transfer to a single chain); needs a codon `γ(β)` measurement that doesn't exist; DWE is engineered P-independent + GC-smooth (Supp Note 1, S21). `../../experiments/exp5-gap-vs-multimodality/` shows `γ_eff` collapsing 1–2 orders at β≥2 but on a **bipartite RBM, not codon**, and "NOT PASSED (strict); mechanism confirmed". **Defer** (blocked on a measurement). |
| 4 | cluster-wall-ising | cluster-moves | literal/conjectured → **not a parent-project quantity** | DWE per-position chains are tiny (avg **2.47 spins**/pos, `claims-ledger.md`; K_max=6); a within-position O(K²)→O(K) wall-move *heuristically* caps at **~3.5× avg** (heuristic from the chain length, **not** a verified bound); the 2000× Potts-vs-Ising *sweep* gap is *global* L=1273 cost, not intra-position diffusion; Wolff/SW is sequential + needs host round-trips → not a TSU primitive. (No cluster impl in the repo/thrml; only a literature ref in `../upstream/ising/potts_to_ising.md`.) |
| 5 | pt-ising-hard | parallel-tempering | literal/**validated** → **untested on codon / deprioritized** | `validated` is false: reversible PT is `[conjectured]`; `../../experiments/exp14-operational-reread/`'s 2.42× is **compute-normalized, small-RBM (m=5), and "moves NO claim-status tag"** (exp14:27). **Cost model:** on a chip, energy ∝ total spin-flips = sweeps × R replicas × N × E_cell; exp14's speedup is **already work-normalized** (`speedup = T_O / (T_O*(PT)·work_PT)`, `work_PT≈1.5R`, exp14:28), so the energy/work-win threshold is compute-normalized speedup **> 1** (the 2.42× clears it on the small RBM) — **not** "> R" (that double-counts the replicas). PT is deprioritized **because its premise is untested/contradicted on codon, not by a break-even theorem**: the hard setting is plausibly w_GC-dominated (adaptive-GC *controller* stability, Supp Note 4), not deep competing-terms multimodality; the **cross-method** spread (1.70% hard vs 3.61% std, rep2) is between methods and **does not diagnose sampler metastability**. Mark **untested/deprioritized, not energy-refuted.** |
| 6 | barrier-stuck-detect | barrier-conductance | literal/conjectured → analogy | **Energy-neutral by construction** (holds total `K` fixed). `../../experiments/exp7-barrier-conductance/` watershed is a **scoped existence demo on N≤14 RBM** (global Cheeger `γ≤2Φ̂` held on all 64 cells; 25/64 crossable) — not a scalable per-chain runtime detector, and adds host-side detection the chip model doesn't credit. Quality headroom is small: best-of-512 is only **~1.02% (std) / 0.81% (hard)** below the mean (240.54/243.01; 449.17/452.83). (The 0.26% sometimes quoted is the hard chain CoV 1.09/452.83, *not* the best-vs-mean gap.) |
| 7 | width-vs-depth | ESS | literal/solid → refuted | **Energy-neutral by construction.** Chain CoV is small (≈0.24–0.35%, rep2 std/mean), which **does not prove a single basin** but gives **no positive evidence** of multimodal trapping → rugged-trapping premise **unsupported**; governing statistic is order-statistics, which has no parent-project source. |
| 8 | overrelax-potts | gamma | literal/conjectured → refuted | Potts `steps_per_sample` already 1 → **no per-rung sweep to compress** (only marginal rung-count reallocation, at 0.84 nJ); overrelaxation is absent from the parent project; ill-posed on an *unordered* categorical draw (no canonical detailed balance without an auxiliary Metropolis step → contradicts the "no extra FLOPs" claim). |

---

## Both-targets analysis

- **(a) Algorithmic / GPU win — real now.** The Ising/DWE path runs 2×10⁴ (std) / 4×10⁴ (hard) total
  sweeps; chip `E = K·N·E_cell` and *idealised* GPU energy (FLOPs/peak·TDP) are **exactly linear in `K`** —
  std = 81.8 nJ / ~20 mJ (K=2e4, = rep3); hard = 163.6 nJ / ~40 mJ (K=4e4, a new derivation extending the
  same model — rep3 audits std only, `energy_audit.py:10`). A c-fold per-chain cut takes each to its value/c.
  The **measured** GPU energy is **not** linear in `K`: `../replication/rep3-energy-audit/` measured 2×10⁴
  sweeps (std) = 4.63 s ×
  140 W ≈ 648 J, but measured ≫ idealised by 4–5 orders because of a launch/host **overhead floor on tiny
  kernels** that does not scale with sweeps — so **do not extrapolate 648/c**; re-benchmark each config.
  **If** the parity floor is below 2000/step, a verified c-fold cut is an immediate saving on the linear
  axes and a *measured* saving to be benchmarked. Honest bound: Ising is already the *worst*-scoring method
  (243 vs 234), so the cut is gated by the parity band and could be small or zero — **measure, don't
  assert.**
- **(b) Propagation into the 10⁵–10⁹× chip figure — none (structural).** Ratio-invariance is **exact for
  the chip + idealised-FLOP models** (both pure `K`-linear). It is **not** exact for the *measured* RTX
  ratio (overhead floor), and the chip number is **per single chain** while GPU timing is 512-chain — so
  any new ratio claim must **normalize and re-benchmark first**, not reuse the rep3 7.9×10⁹×. What a cut
  *can* honestly do: **extend the algorithmic advantage** — fewer FLOPs to the same Table-2 score narrows
  the Ising-vs-Potts **idealised-FLOP gap (≈2×10⁹/1.3×10⁶ ≈ 1.5×10³**; the ~100× is the *separate*
  chip-energy ratio 82/0.84 nJ) and lowers the absolute Ising energy feeding the total. The chip-side
  propagation is arithmetic but **model-audited** (`E_cell` rests on DTM arXiv:2510.23972 App. E; no codon
  TSU exists); only the idealised-FLOP / measured-GPU side is GPU-grounded.

---

## Ranked plan

1. **`ising-sweep-ablation` (recast)** → `../phase2/exp1-ising-sweep-ablation/`. Brute-force
   `--steps_per_sample` down-sweep on the Ising/DWE path; parity = a **contemporaneous in-harness**
   2000/4000-sweep baseline (rep2 as cross-check), confirmed on held-out seeds. *Not* an ESS prediction.
   Cheapest, most energy-bearing, lowest-risk test of the one genuine open question. **✓ DONE
   (2026-06-21):** ~2× over-provisioned (floor 1000 std / 2000 hard, `c=2.00×`, all seeds; STD strong
   pass, HARD ≥2× cut) — see [`report`](../phase2/exp1-ising-sweep-ablation/report.md).
2. **`budget-three-factor`** — same `K`-linear lever at finer granularity (per-rung B-vs-K split).
   **Fold into #1** as a secondary non-uniform per-rung allocation axis; do not run separately.
3. **`schedule-gap-tuned`** — overhead-free rewire, but **blocked** on a codon `γ(β)`/specific-heat
   measurement that doesn't exist yet. Defer.
4–8. **`cluster-wall-ising`, `pt-ising-hard`, `barrier-stuck-detect`, `width-vs-depth`, `overrelax-potts`**
   — deprioritized: bounded ceiling / new kernel / energy-neutral by construction / rugged-trapping
   premise *unsupported* / negligible `K` headroom; **`pt-ising-hard` is untested-on-codon, not
   energy-refuted.** Retained above as scoped refuted-or-deferred hypotheses, each graded no stronger than
   its evidence — **not** silently dropped.
