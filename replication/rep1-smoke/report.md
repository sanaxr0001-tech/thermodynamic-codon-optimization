# rep1 — pipeline smoke + problem verification  (report)

**Status:** P1 ✓ (reproduced), P2 ✓ (verified — discrepancy surfaced), P3 ✓ (pipeline runs).

## P1 — N = 3,147  ✓ *empirically measured (deterministic)*

`verify_problem.py` on `problem.SPIKE_PROTEIN_SEQ`:
```
L = 1273   N_spins = 3147   avg = 2.472 spins/position
K distribution = {1:26, 2:508, 3:76, 4:414, 6:249}
```
Check: 26·0 + 508·1 + 76·2 + 414·3 + 249·5 = **3147** ✓. Matches the paper exactly (N=3147, avg 2.47).
The upstream `ising/potts_to_ising.md` hand-estimate of "~2,610" is simply wrong; the real computed N is
**3147**. → ledger **N=3147 `[reproduced]`**.

## P2 — sequence provenance  ✓ *verified; discrepancy surfaced*

`problem.py`'s spike (used by Potts/Ising) and the GA's hardcoded copy
(`qodon/fast_ga/run_spike.py`) are **not identical**:
```
identical = False;  len match = True;  total substitutions = 1
position 717:  problem.py = 'V'   GA = 'F'
```
- `problem.py` has **V**aline at 717 (4 codons → 3 DW spins) → N=3147.
- the GA copy has **F** (Phenylalanine, 2 codons → 1 spin) → N=**3145**; this matches the **canonical
  SARS-CoV-2 spike** (UniProt P0DTC2 has F at that locus).
- **Consequence:** the Potts/Ising path and the GA path optimize a protein differing at **1 of 1273**
  positions. The paper's stated N=3147 corresponds to the `problem.py` (V) variant. The effect on scores
  is bounded (one position); it does **not** undermine the parity comparison but is a real upstream
  inconsistency. → ledger note **`[discrepant]` (minor)**, recorded not buried.

## P3 — pipeline runs end-to-end  ✓ *empirically measured*

A full-sequence Ising run (512 chains, N=3147, 2000 sweeps = 1/10 scale, CPU) completed in **45 s wall**,
logging `3147 Ising spins`, final energy 245.9 ± 1.0, best 243.5 — already essentially the paper's
standard Ising (243.0 ± 0.8). This confirms the host orchestration + DWC sampler run correctly at full
scale (the unit tests already covered correctness; this covers the end-to-end pipeline). Potts and GA
pipelines are exercised in rep2.

## Verdict

N=3,147 reproduced; spike-sequence single-residue discrepancy (V717/F717) surfaced and characterized;
pipeline validated end-to-end. Proceed to rep2 (paper-exact Table-2 runs).
