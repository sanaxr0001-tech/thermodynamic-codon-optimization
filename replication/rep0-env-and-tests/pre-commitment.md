# rep0 — environment + upstream test suite  (pre-commitment)

**Tier:** smoke. **Goal:** establish a reproducible env on the RTX 4060 and validate the upstream
encoding/sampler machinery via the authors' own test suite, *before* any paper-scale run.

## Predictions

- **P1 (env):** `uv sync` resolves a clean env (thrml from GitHub + JAX) against the pinned `codon_opt`
  @ `7c77179` and the pinned thrml.
- **P2 (correctness):** the upstream `pytest tests/` passes 100% — in particular the DWE spin↔Potts
  round-trip, the Ising-energy = Potts-energy + const equivalence, the 4-coloring validity, and the
  >95% constraint-satisfaction sampler check.
- **P3 (GPU):** after installing a CUDA jaxlib, `jax.devices()` reports the RTX 4060 and a GPU matmul
  runs.

## Pass criteria

- P2: **all** upstream tests pass (this is the gate; a failure halts and is surfaced, not worked around).
- P1, P3: env reproduces and the GPU is visible to JAX (P3 may fall back to CPU if CUDA install fails —
  noted, not fatal, since the workload also runs on CPU).

## Method

`cd upstream && uv sync` then `uv run --extra dev pytest tests/`; then
`uv pip install "jax[cuda12]==0.10.1"` and a `jax.devices()` + matmul check.
