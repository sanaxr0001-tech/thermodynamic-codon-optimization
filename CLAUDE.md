# CLAUDE.md — Codon Optimization sub-project

> **Standalone-repo note (2026-07-05).** This sub-project was **extracted from the `thermodynamic-codon`
> monorepo into its own git repo** (`thermodynamic-codon-optimization`) via `git subtree split` — the 4
> codon commits are preserved. The parent methodology project it descends from is now **external**
> (it remains in the origin monorepo). Every `../…` / `../../…` link to parent-project root material (the parent methodology project's
> CLAUDE.md, synthesis, experiments, literature, and log notes) is now a **provenance citation**,
> not a navigable path — the same discipline the parent project itself adopted when it was extracted from the QML
> monorepo. Intra-repo links (within this repo) still resolve. Pre-extraction commit SHAs cited in
> prose/`log.md` refer to the origin monorepo's history. `upstream/` (GPL-v3) was never tracked and did
> not transfer — see the repo-local `.gitignore`.

**This file defers to the (now external) root CLAUDE.md of the parent methodology project.**
Everything there (claim-status discipline, append-only `log.md`, immutable upstream sources, **no `Co-Authored-By`
trailer**, one-way cross-references) applies here and is restated in the codon-specific sections below.

## What this sub-project is

A **downstream child** of the parent methodology project: it replicates and audits
arXiv:2606.17327 (codon optimization on thermodynamic hardware), then (Phase 2, deferred) applies the
parent project's methodology to the codon sampler. It is **optimization/sampling at fixed weights**, not EBM/DTM
*training* — so the parent project's `Q` spine applies only by analogy.

## One-way cross-references (the binding rule)

- This sub-project may reference the parent project's synthesis, experiments, and literature notes
  freely (downstream → upstream).
- **Never add a reference to `codon-optimization/` from any parent-project root file** (index.md, the spine,
  parent-bridges, etc.). The parent-project root does not know this child exists. Same discipline the parent project keeps
  toward its own parents.

## `upstream/` is third-party and gitignored

- `upstream/` is a clone of `codon_opt` @ `7c77179…` — **never edit it**, **never commit it** (its
  `qodon/` GA baseline is **GPL-v3**; the clone is gitignored). To reproduce, re-clone at that SHA.
- Our own code lives in `harness/`. Wrappers *call* upstream modules; they do not modify them.

## Replication-status tags (the downstream analogue)

Defined in [`synthesis/claims-ledger.md`](synthesis/claims-ledger.md):
`[paper-claim]` → `[reproduced]` (matched a pre-committed tolerance on our hardware; cite a `repN/report.md`)
/ `[model-audited]` (rests on a model we can't measure — e.g. the TSU energy; never upgraded to
`[reproduced]`) / `[discrepant]`·`[partial]` (mismatch — **surface it, don't bury it**).

## Experiment convention (mirrors the parent project's experiments notes)

Per `replication/repN-*/`: a **`pre-commitment.md`** (predictions + pass criteria, written *before* the
run) and a **`report.md`** (claim-precision: empirically-measured vs formula/arithmetic-confirmed; matched
pre-commitment?). Tier order: **zero-compute → smoke → GPU**. A verdict that moves a ledger tag to
`[reproduced]` must cite the pre-commitment criterion + the report result, then append to `log.md`.

## Key replication gotchas (from the upstream code map — see log.md Phase 0)

1. **Table 2 "score" = qodon `SeqScorer`**, not the sampler's optimization energy; capture it via
   `script_utils.compute_qodon_score` (it is only in `run_log_*.txt`, not `results.json`).
2. **Paper configs ≠ CLI/README defaults.** Use Tables S4–S6 explicitly: Potts `n_samples=10,
   steps_per_sample=1, η=1.0`; Ising `n_samples=10, steps_per_sample=2000(std)/4000(hard), η=0.9,
   n_const_P_steps=5`; set every β/P/weight flag. `--seq spike_protein` selects the full L=1273.
3. **N=3,147 is sequence-derived** — verify the logged `n_total_spins`.
4. **Energy/FLOP accounting** exists only in `qodon/fast_ga/energy_comparison.py` (hardcoded); the paper's
   Table 3 is partly computed outside the repo. rep3 rebuilds it transparently.
