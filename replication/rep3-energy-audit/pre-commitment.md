# rep3 — energy audit = Tables 3 / S2 / S3  (pre-commitment)

**Tier:** zero-compute (arithmetic) + one GPU measurement. **Goal:** check whether Claim B (10⁵–10⁹×
energy advantage) holds — decomposed into what is *checkable* vs what is a *model estimate*.

## Part 1 — arithmetic (zero-compute), `energy_audit.py`

Re-derive, from first principles, and compare to the paper:
- **B-TSU**: `E_Ising = K·N·E_cell` (expect 82 nJ); Potts `10×0.084 nJ` (expect 0.84 nJ).
- **B-GPU idealised**: `FLOPs/peak×TDP` on RTX-3090 spec (expect 13 µJ / 20 mJ / 59 mJ).
- **B-GPU measured (paper's)**: `wall×TDP` from Table S3 wall-times (expect 245 mJ / 84 J / 21 J).
- Full **ratio column** of Table 3; reconcile `qodon/fast_ga/energy_comparison.py` hardcoded figures.

**Pass:** every recomputed value within 20% of the paper's stated number (deterministic arithmetic).
→ B-GPU.1 `[reproduced]`; B-TSU `[model-audited]` (arithmetic OK, but rests on E_cell from DTM App. E).

## Part 2 — measured GPU wall-clock on OUR RTX 4060, `measure_gpu.py`

Time the JIT-compiled Potts and Ising samplers at paper configs (512 chains; Potts 10 sweeps, Ising
2×10⁴ sweeps), warmup + timed run, `block_until_ready`. GA wall-clock comes from `run_spike.py`'s own
printed timing (rep2). Energy = `wall × TDP(4060)` (record the card's actual TDP via `nvidia-smi`).

**Predictions:**
- The workloads are tiny → execution dominated by launch/compile overhead, so **measured ≫ idealised**
  (the paper's central qualitative point). We expect our measured GPU energies to be within ~1–2 orders
  of the paper's measured column (our 4060-laptop ≠ their 3090/4080-laptop, so not identical).
- The Potts sampler is the cheapest; Ising the most expensive (≫ Potts); GA between.

**Pass:** measured-vs-idealised gap reproduced (measured ≫ idealised); ordering Potts < GA < Ising for
wall-clock; magnitudes within ~2 orders of the paper. → B-GPU.2 `[reproduced]` (methodology + magnitude;
exact identity not expected on different hardware).

## Honest ceiling

**B-TSU never becomes `[reproduced]`** — there is no TSU to measure. The audit confirms the *arithmetic*
and traces E_cell to its source; the claim's truth rests on the DTM hardware model (an upstream source), which
we defer to rather than re-validate. The headline 10⁵–10⁹× combines a `[reproduced]` GPU side with a
`[model-audited]` TSU side — stated as such.
