# Claims ledger — what arXiv:2606.17327 asserts, and our verdict

The tracking artifact for Phase-1 replication. Each paper claim gets a **replication-status tag** (the
downstream analogue of the parent project's claim-status discipline — see root `CLAUDE.md`). Tags grade *our
verification*, not the paper's correctness.

| Tag | Meaning |
|-----|---------|
| `[paper-claim]` | as stated in the paper; not yet checked here. |
| `[reproduced]` | we re-ran on our hardware and matched a **pre-committed** tolerance (cite the `repN/report.md`). The empirical analogue of the parent project's `validated`. |
| `[model-audited]` | rests on a model/assumption we audited (assumptions named) but **cannot empirically measure here** (no TSU). Never upgraded to `[reproduced]`. |
| `[discrepant]` / `[partial]` | we checked and found a mismatch or only-partial match — **surfaced, not buried.** |

**Discipline:** a tag moves to `[reproduced]` only with a linked `repN/report.md` whose `pre-commitment.md`
was filed before the run. Discrepancies are recorded here, never edited away.

## Phase-1 progress (live — see each `replication/repN/report.md`)

| Item | Tag | Evidence |
|------|-----|----------|
| DWE correctness | **`[reproduced]`** | rep0: upstream `pytest` **49/49** (spin↔Potts round-trip, Ising=Potts+const energy, 4-coloring, >95% constraint-sat) |
| N = 3,147 spins | **`[reproduced]`** | rep1: `problem.py` spike → **exactly 3147**, avg 2.472/pos (the `potts_to_ising.md` "~2610" estimate is wrong) |
| Spike-sequence provenance | **`[discrepant]`** (minor) | rep1: `problem.py` **V717** (N=3147) vs GA/canonical **F717** (N=3145) — 1 of 1273 residues; bounded effect |
| B-GPU.1 idealised | **`[reproduced]`** | rep3: arithmetic reproduces 13 µJ / 20 mJ / 59 mJ **and the full Table-3 ratio column** exactly |
| B-TSU.1/.2 | **`[model-audited]`** | rep3: 82 nJ / 0.84 nJ arithmetic ✓; rests on E_cell (DTM App. E) — **no TSU to measure** |
| A.1 / A.2 quality (6 cells) | **`[reproduced]`** | rep2: every Table-2 cell within ±0.1% (Potts 234.55/445.26, Ising 243.01/452.83, GA 234.82/446.38) |
| A.3 three-method parity | **`[reproduced]`** | rep2: 3-method spread **3.61%** (std) / **1.70%** (hard) — both ≤ ~4% |
| B-GPU.2 measured | **`[reproduced]`** | rep3: RTX 4060 wall (Potts 8 ms / Ising 4.6 s / GA 24 s); measured≫idealised by 4–5 orders; TSU vs our Ising ≈8×10⁹× (absolute higher on slower laptop GPU — documented) |
| GC-stability | **`[reproduced]`** | rep4: direct rule period-2 ρ∈{0.273,0.638}, λ∈{−7.25,+11.91}, flip 1.00; adaptive ρ→0.501; threshold k≈1 — all match Fig S1 |

## Overall verdict — Phase 1 complete: **the paper reproduces**

- **Claim A (quality parity): fully reproduced** — all 6 Table-2 cells within ±0.1%; 3-method spread
  3.61% (std) / 1.70% (hard), both ≤ ~4%.
- **Claim B (energy 10⁵–10⁹×): GPU side reproduced, TSU side model-grounded (by necessity).** The
  idealised arithmetic is exact, and our RTX-4060 measurement confirms the GPU is hugely inefficient on
  this tiny workload (measured ≫ idealised by 4–5 orders) — on our slower GPU the TSU advantage is ~10⁹×
  (top of the band). But the codon problem was **never run on a thermodynamic chip** (none exists); the
  82 nJ is a prototype-validated *model extrapolation*, so the TSU half stays `[model-audited]`, never
  `[reproduced]`.
- **Secondary (adaptive-GC stability): reproduced** (Fig S1 near-exact). **DWE machinery + N=3147: reproduced.**
- **One minor discrepancy:** the GA's spike copy differs from `problem.py` at residue 717 (V/F) — bounded,
  recorded, not buried.

**Bottom line:** the paper's results are sound and reproducible. The only part that is *not* an empirical
reproduction — and cannot be — is the thermodynamic-chip energy, which is an honest projection.

---

## Phase-2 progress — measured ablations (downstream of the parent project bridge)

Phase-2 applies the parent project's methodology to the codon sampler **by analogy only** (optimization at fixed
weights, not EBM/DTM training). These are **original measured findings**, not paper-claim reproductions,
so they carry the parent project's `conjectured` tag (analogy to the mixing/budget machinery) and are recorded here
as *measured ablations* — never `solid`, never an `ESS = γK/2` validation.

| Item | Tag | Evidence |
|------|-----|----------|
| **Ising/DWE sweep-budget ~2× over-provisioned** | **`conjectured` (measured, by analogy)** | exp1 (`../phase2/exp1-ising-sweep-ablation/report.md`): per-chain final-energy parity floor `steps_per_sample = 1000` std / `2000` hard, `c = 2.00×`, on seed 42 **and** held-out {1,7}; contemporaneous matched-seed baselines reproduce rep2 (243.0±0.85 / 452.8±1.1) to ±0.02. **STD STRONG PASS** (P2.1 `≤1000` + P2.2); **HARD ≥2× cut**. Blind-verified by 3 adversarial recomputes (0 fundamental issues). |

- **What it means:** the paper's hand-set 2000 (std) / 4000 (hard) Gibbs sweeps-per-rung is ~2×
  over-provisioned at the Table-2 parity band. A 2× per-chain cut **halves** the Ising absolute energy on
  the K-linear axes (chip 81.8→40.9 nJ std / 163.6→81.8 nJ hard; idealised GPU 19.7→9.83 mJ / 39.3→19.7 mJ)
  and gives a **measured** ~1.93× / 1.94× GPU-energy cut (overhead floor; re-benchmarked per config, never
  `648/c`). This **extends the algorithmic factor**; it does **not** widen the chip-vs-GPU ratio
  (ratio-invariance, P0.3 — bit-identical at every `c`).
- **Scope / honesty:** Ising is SA→`argmin` (no averaging window ⇒ ESS does not apply); the chip energy is
  `[model-audited]` (E_cell from DTM arXiv:2510.23972, no codon TSU exists). SeqScorer at the std floor
  rises +0.25–0.46% (= the P2.1 ±0.5% best-quantity it passes) — surfaced, not buried. Bounds the **tested
  grid**, not the budget in general (SA need not be monotone in sweeps; here it was).

---

## Claim A — Optimization-quality parity  *(Table 2; empirically reproducible)*

> All three methods (Potts, Ising/DWE, GA) reach comparable scores under both weight settings, within
> ~4% of each other → quality is interchangeable, energy is the differentiator.

**Methodology note (from code map):** Table 2's reported number is the **qodon `SeqScorer` score**
(`qodon/scoring.py`, weights from `qodon/constants.py`), *not* the sampler's optimization energy. The
Potts/Ising mains log it to `run_log_*.txt` but save only `total_energy` to `results.json`. Our wrapper
must capture the SeqScorer score (`script_utils.compute_qodon_score`). The GA path scores via a JAX
reimplementation cross-checked against `SeqScorer` to 1e-5.

| # | Sub-claim (mean score ± std, 512 chains) | Status |
|---|------------------------------------------|--------|
| A.1 std | Potts 234.6±0.2 · Ising 243.0±0.8 · GA 234.8±0.4 (best 234.0/240.5/233.9) | `[paper-claim]` → rep2 |
| A.2 hard | Potts 445.2±1.0 · Ising 452.8±1.1 · GA 446.4±1.0 (best 444.0/449.2/444.4) | `[paper-claim]` → rep2 |
| A.3 | 3-method spread ≤ ~4% under both settings | `[paper-claim]` → rep2 |

**Pass criterion (pre-commit in rep2):** reproduce each mean within a stated tolerance and the ~4%
inter-method spread, on our RTX 4060, at paper-exact configs (Tables S4–S6).

---

## Claim B — Energy advantage: 10⁵–10⁹× vs GPU  *(Table 3 — a MODEL ESTIMATE, not a measurement)*

Decomposed by what is actually checkable:

| # | Component | Value | Status | How we check |
|---|-----------|-------|--------|--------------|
| B-TSU.1 | Ising chip = K·N·E_cell | 82 nJ | `[model-audited]` | re-derive arithmetic (2×10⁴·3147·1.3 fJ); trace E_cell≈1.3 fJ to DTM (arXiv:2510.23972) App. E. **No TSU to measure.** |
| B-TSU.2 | Potts chip (projected p-dit) | 0.84 nJ | `[model-audited]` | re-derive 10·0.084 nJ/sweep; note `energy_comparison.py` hardcodes a *different* figure (10·256·1e-10 J) — reconcile. |
| B-GPU.1 | idealised (FLOPs/peak×TDP), 3090 | 13 µJ / 20 mJ / 59 mJ | `[paper-claim]` → rep3 | reproduce from FLOP counts (Table S2) + 3090 spec (35.6 TFLOPS, 350 W). Pure arithmetic. |
| B-GPU.2 | measured (wall×TDP), 3090/4080-lap | 245 mJ / ~84 J / 21 J | `[paper-claim]` → rep3 | **measure wall-clock on our RTX 4060 Laptop** for each method; ×our TDP. Same methodology, same GPU class as their Ising (4080-laptop extrapolation). Compare magnitude, not identity. |
| B.overall | 10⁵–10⁹× advantage | — | `[paper-claim]` → rep3 | ratio arithmetic from the above. |

**Pass criterion (pre-commit in rep3):** the GPU-idealised arithmetic reproduces Table 3; our measured
GPU wall-clock × TDP lands within ~1 order of magnitude of the paper's measured column; B-TSU arithmetic
checks out and is documented as model-grounded (assumptions named). **B-TSU never becomes `[reproduced]`**
— there is no hardware to measure; the honest ceiling is `[model-audited]`.

---

## Secondary claim — Adaptive-GC controller stability  *(Supp Note 4 / Fig S1; reproducible)*

> The naive *direct* rule λ = λ_true(ρ_t) is unstable above feedback gain k = 2w_GC/(3L) ≈ 1 — it locks
> into a period-2 limit cycle (ρ ∈ {~0.27, ~0.64}, λ ∈ {~+11.9, ~−7.3}). The *integral* (adaptive) rule
> clamped to λ_true is stable (eigenvalues {0, 1−ηχ}, independent of w_GC).

Status: **`[reproduced]`** (rep4). Direct rule → period-2 cycle ρ∈{0.273,0.638}, λ∈{−7.25,+11.91},
flip rate 1.00, |ρ−0.5|≈0.19; adaptive → ρ→0.501, λ→−0.016, |ρ−0.5|≈0.004; threshold transition at k≈1.
All quantitatively match Fig S1 a–d. The clamp is implemented in `problem.py:adapt_gc_coeff`.

---

## Verification sub-items surfaced by the code map (check during rep1–rep2)

- **N = 3,147 spins** is sequence-derived (`Σ max(K−1,0)` over the code's `SPIKE_PROTEIN_SEQ`). One source
  (`ising/potts_to_ising.md`) hand-estimates ~2,610 for a 1273-AA spike → **verify the logged
  `n_total_spins` equals 3,147**; if not, surface the sequence discrepancy. Status: `[paper-claim]` → rep1.
- **DWE correctness**: upstream tests assert spin↔Potts round-trip and Ising-energy = Potts-energy + const
  → `pytest` validates the encoding. Status: → rep0.
- **Spike sequence provenance**: Potts/Ising mains use the shared `problem.py:SPIKE_PROTEIN_SEQ`; GA scripts
  hardcode their own copies (agent flagged minor textual differences between copies) → confirm all three
  methods run the identical L=1273 sequence. Status: → rep1.
