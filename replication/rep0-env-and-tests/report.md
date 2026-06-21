# rep0 — environment + upstream test suite  (report)

**Status:** P1 ✓, P2 ✓ (CPU); P3 pending CUDA install.

## Env (P1) — ✓ *empirically established*

`uv sync` in `upstream/` (codon_opt @ `7c77179`) resolved cleanly:
- python 3.13.12, **jax/jaxlib 0.10.1**, **thrml 0.1.3** (git `dd067854`), numpy 2.4.6, scipy 1.17.1,
  equinox 0.13.8, matplotlib 3.10.9, biopython 1.87, pandas 3.0.3, python-codon-tables 0.1.18.
- Build of `thrml` from GitHub succeeded.

## Upstream tests (P2) — ✓ *empirically measured*

```
JAX_PLATFORMS=cpu uv run --extra dev pytest tests/ -q
→ 49 passed in 15.41s
```
Matches the pre-commitment pass criterion (100%). This validates the load-bearing encoding machinery:
- **DWE round-trip** (`spin_to_potts∘potts_to_spin = id`), incl. K=1 (0-spin) positions, batched.
- **Ising-energy = Potts-energy + const** across all enumerated states (4 cases) — the Potts→Ising
  compile is energy-faithful up to a constant offset.
- **4-coloring validity** (no two same-color spins share an edge) — block-Gibbs correctness.
- **Constraint satisfaction >95%** at P=10 — the sampler produces valid domain-wall states.
- GC-adaptation moves the GC fraction toward target; GC-coefficient differentiability.

## GPU (P3) — ✓ *(with a loader-path fix)*

`jax[cuda12]==0.10.1` installed (jax-cuda12-plugin/pjrt + NVIDIA cu12 libs). The runtime check first
failed `RuntimeError: Unable to load cuSPARSE` (the pip NVIDIA libs weren't on the loader path); resolved
by exporting `LD_LIBRARY_PATH` to the venv's `nvidia/*/lib` dirs → `jax.devices() == [CudaDevice(id=0)]`
(**NVIDIA RTX 4060 Laptop GPU**). GPU gave ~75× speedup on the GA and ran the full 2×10⁴-sweep Ising in
~4.6 s.

**To run on the GPU, set the loader path first:**
```bash
cd codon-optimization/upstream
export LD_LIBRARY_PATH=$(python3 -c "import glob;print(':'.join(sorted(glob.glob('$PWD/.venv/lib/python3.13/site-packages/nvidia/*/lib'))))")
LD_LIBRARY_PATH="$LD_LIBRARY_PATH" uv run python -m potts.main ...
```
CPU remains a valid fallback (quality numbers are hardware-independent).

## Verdict

Env reproducible; **upstream DWE/sampler machinery validated on CPU (49/49)**. Ledger item "DWE
correctness" → supported. No tag moves yet (rep0 is an env/correctness gate, not a paper-claim run).
