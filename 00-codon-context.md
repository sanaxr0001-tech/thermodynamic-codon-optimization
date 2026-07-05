# 00 — Codon Optimization: research context

## Central question

**Do the claims of Jelinčič & Walker (arXiv:2606.17327v1) hold up to independent replication?** The paper
maps mRNA codon optimization to Ising/Potts sampling and asserts (A) three methods reach interchangeable
optimization quality on the SARS-CoV-2 spike protein, and (B) a thermodynamic sampling unit (TSU) would
solve it using **10⁵–10⁹× less energy** than a GPU. We re-run their released code at paper-exact configs,
reproduce Tables 2/3 and Fig S1, and **audit** the energy claim (which is a hardware *model estimate*, not
a measurement).

## Two-claim framing (what "valid" means for each)

1. **Quality parity (Claim A)** — *empirically reproducible.* Run the samplers + GA, compare the qodon
   `SeqScorer` scores. Either the numbers reproduce or they don't.
2. **Energy advantage (Claim B)** — *a model estimate.* `E_Ising = K·N·E_cell` with `E_cell≈1.3 fJ` from
   the **DTM paper** (arXiv:2510.23972, App. E — an *upstream source*); GPU = FLOP-count and
   wall-clock×TDP. "Validating" it means **auditing the model + FLOP counts** and **reproducing the GPU
   wall-clock side on our own RTX**, *not* measuring a TSU (we have none). The honest ceiling for the TSU
   side is `[model-audited]`.

See [`synthesis/claims-ledger.md`](synthesis/claims-ledger.md) for the itemized claims + pass criteria.

## Scope

**In scope (Phase 1):**
- Reproduce Table 2 (quality, both settings, 3 methods, 512 chains) — `replication/rep2`.
- Audit Table 3 / S2 / S3 (energy + FLOPs) and measure GPU wall-clock on our RTX — `replication/rep3`.
- Reproduce Fig S1 / Supp Note 4 (adaptive-GC stability) — `replication/rep4`.
- Run upstream `pytest` (DWE round-trip, energy-equivalence, 4-coloring, constraint satisfaction) — `rep0`.
- Verify N=3,147 is what the code's spike sequence actually yields.

**Phase 2 (STARTED 2026-06-21):** using the parent project's Q / spectral-gap / barrier-conductance /
parallel-tempering methodology to *analyze* the codon sampler. The correlation analysis is filed in
[`synthesis/codon-bridge.md`](synthesis/codon-bridge.md) — finding: no literal/predictive
methodology→codon bridge survives (Q/ESS is a category error for fixed-weight SA→argmin); the one surviving lever
is an empirical Ising sweep-budget ablation (`phase2/exp1-ising-sweep-ablation/`, verdict pending the run).
Still out: production codon-opt extensions (mRNA secondary structure, CpG, UTR terms); building real p-dit
hardware estimates beyond auditing the paper's.

## Relation to the parent project (one-way, downstream)

This sub-project is a **downstream child** of the parent methodology project — exactly as the parent project is
downstream of its three parents. **Cross-references are one-way:** codon-optimization may reference the
parent project's `synthesis/` and `experiments/` freely; **nothing in the parent-project root references this sub-project.**
The codon problem shares the parent project's *substrate* (block-Gibbs on sparse Ising/Potts graphs, simulated
annealing, mixing) but is **optimization/sampling at fixed weights**, not EBM/DTM *training* — so the Q
("trainability") spine applies only by analogy, to be examined in Phase 2.

The paper's load-bearing self-citation `jelincic2025dtm` (= **arXiv:2510.23972**, the DTM paper) is already
an upstream source; we cite it by arXiv id and **defer parent-owned material** (the TSU
energy model, THRML) to the parent rather than re-deriving.

## Ingest queue / roster

| Step | What | Tier | Status |
|------|------|------|--------|
| rep0 | env + upstream pytest | smoke | pending env |
| rep1 | pipeline smoke (truncated seq, few chains/sweeps); verify N, seq | smoke | — |
| rep2 | quality parity = Table 2 (paper-exact, both settings) | GPU | — |
| rep3 | energy audit = Tables 3/S2/S3 + RTX wall-clock | zero-compute + 1 GPU measure | — |
| rep4 | adaptive-GC stability = Fig S1 | CPU/GPU small | — |

Hardware: **NVIDIA RTX 4060 Laptop GPU (8 GB)** — same *class* as the paper's RTX-4080-Laptop Ising
wall-time extrapolation; their idealised numbers are RTX-3090 spec arithmetic (reproducible regardless).
