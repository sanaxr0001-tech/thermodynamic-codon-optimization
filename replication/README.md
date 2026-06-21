# `replication/` — Phase-1 experiments

Mirrors the wiki's [`../../experiments/README.md`](../../experiments/README.md) convention, lightly.

## Convention

Each experiment is a directory `repN-short-slug/` containing:

- **`pre-commitment.md`** — written **before** the run: the prediction(s), the **pass criteria**, and the
  exact config/grid. Frozen before execution.
- **`report.md`** — written **after**: for each prediction, state whether it was *empirically measured*
  vs *arithmetic/formula-confirmed*, and whether it matched the pre-commitment. A verdict that moves a
  [`../synthesis/claims-ledger.md`](../synthesis/claims-ledger.md) tag to `[reproduced]` cites the
  pre-commitment criterion + the report result.
- Runner code / wrappers (calling `../upstream/` and `../harness/`), `results.json`, plots, run logs.

## Tier order: zero-compute → smoke → GPU

Extract the most decision-relevant result with the least environmental risk first; escalate compute only
once the cheap tier pays off.

## Roster

| Dir | What | Tier | Ledger items |
|-----|------|------|--------------|
| `rep0-env-and-tests/` | env provenance + upstream `pytest` (DWE round-trip, energy-equivalence, 4-coloring, constraint satisfaction) | smoke | DWE correctness |
| `rep1-smoke/` | truncated-seq / few-chain / few-sweep run of all 3 methods; verify `n_total_spins`=3147 + spike-seq provenance | smoke | N=3147, seq provenance |
| `rep2-quality-parity/` | Table 2 — paper-exact, 512 chains, both settings, all 3 methods | GPU | A.1, A.2, A.3 |
| `rep3-energy-audit/` | Tables 3/S2/S3 — re-derive FLOPs/energy; measure GPU wall-clock on our RTX; audit B-TSU | zero-compute + 1 GPU measure | B-TSU.*, B-GPU.* |
| `rep4-adaptive-gc/` | Fig S1 / Supp Note 4 — direct vs adaptive GC rule, k≈1 threshold | CPU/GPU small | GC-stability |

Hardware: NVIDIA RTX 4060 Laptop (8 GB). Env: `../upstream/.venv` (uv; jax 0.10.1, thrml 0.1.3). The
GPU-energy *idealised* numbers are RTX-3090 spec arithmetic (reproducible on any box); the *measured*
numbers are wall-clock × TDP on our card (same class as the paper's RTX-4080-Laptop Ising extrapolation).
