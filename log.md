# log.md — Codon Optimization sub-project (append-only)

Operations record for the Phase-1 replication of arXiv:2606.17327. Append only; never delete. Mirrors the
parent-project root's `log.md` discipline.

---

## 2026-06-20 — Phase 0: scaffold + INGEST

**Op: scaffold.** Created `codon-optimization/` as a downstream-child subtree of the parent project (one-way refs).
Dirs: `upstream/`, `harness/tests/`, `replication/`, `synthesis/`. Added a
gitignore section to the root `.gitignore` for `codon-optimization/upstream/` (third-party, GPL-v3 in
`qodon/`), `.venv*/`, `runs/`, `wandb/`, `*_smoke*.json`. Confirmed `upstream/` is git-ignored by the
parent repo.

**Op: clone upstream.** `git clone github.com/extropic-ai/codon_opt` → `upstream/`, pinned at
**`7c77179232ab423b100cb20bed5618b93988dd99`** ("initial", 2026-06-10). Built on THRML, pinned by uv at
**`dd067854…`** (thrml 0.1.3).

**Op: vendor the source paper arXiv:2606.17327 (immutable snapshot).** Copied the arXiv v1 PDF
(`Jelincic_2026_CodonOptimization.pdf`, sha256 `81b73f3b…0066f9`), and from the clone: `main.tex`
(`6115a20d…`), `supplement.tex` (`32b13bc3…cef3d9a8`), `refs.bib` (`25bcb7e6…`), `main.pdf`, `supplement.pdf`,
and figure sources `images/{fig1_combined,energy_comparison,fig3_combined,gc_true_oscillation}.pdf`
(`d4b2238e…`, `fd09994f…`, `4160e4a9…`, `d3fbf413…`). Wrote a provenance record and a complete rendering
of the paper (arXiv:2606.17327) — all text, Tables 1–3 + S1–S7, figure inventory with the
arXiv-HTML `x1/x2/x3.png` URLs, all 19 references.

**Op: full paper extraction (firecrawl).** Beyond the `pdftotext` body text, retrieved the arXiv-HTML
render (figure image URLs `x1/x2/x3.png`), the authoritative `main.tex`, and the structured `refs.bib`
— so figures + references are no longer excluded. Nothing omitted.

**Op: code-map (3 Explore agents over `upstream/`).** Key findings (full detail informs the claims ledger
and `repN` pre-commitments):
- **Table 2 "score" = qodon `SeqScorer`** (`qodon/scoring.py`, weights from `qodon/constants.py`), *not*
  the sampler's optimization energy. Mains log it to `run_log_*.txt`; `results.json` saves only
  `total_energy`. GA path JAX-scores and cross-checks vs `SeqScorer` to 1e-5.
- **N=3,147 is sequence-derived** (`Σ max(K−1,0)` over `problem.py:SPIKE_PROTEIN_SEQ`, L=1273). One source
  (`ising/potts_to_ising.md`) hand-estimates ~2,610 → **verify empirically** (mains log `n_total_spins`).
- **Energy/FLOP accounting exists only in `qodon/fast_ga/energy_comparison.py`** (hardcoded, e.g.
  `potts_chip_energy = 10·256·1e-10 J`); the "measured" GPU benchmark there times the **GA**, not the
  Potts sampler. Table 3 is partly computed outside the repo → rep3 rebuilds it transparently.
- **Exact CLI → paper-config mapping** (Tables S4–S6): Potts `--anneal --use_adaptive_gc_coeff
  --n_chains 512 --n_samples 10 --steps_per_sample 1 --beta_min 0.3 --beta_max 100 --gc_coeff_adapt_mult
  1.0 --weight_gc 1.0(std)/2e4(hard) --weight_repeat 0.1/0.2 --seq spike_protein`; Ising `--n_chains 512
  --n_samples 10 --steps_per_sample 2000(std)/4000(hard) --beta_min 2.0/0.5 --beta_max 200/150 --P_min
  2.0/4.0 --P_max 200/150 --n_const_P_steps 5 --gc_coeff_adapt_mult 0.9 --use_adaptive_gc_coeff`. Defaults
  ≠ README examples — set every flag.
- Upstream `tests/` assert DWE spin↔Potts round-trip, Ising-energy = Potts-energy + const, 4-coloring
  validity, constraint satisfaction >95%, GC-adaptation toward target, GC-coeff differentiability.

**Op: env.** `uv sync` in `upstream/` → `.venv` with **jax/jaxlib 0.10.1**, thrml 0.1.3, numpy 2.4.6,
scipy 1.17.1, python 3.13.12. CPU-only at first (`CUDA-enabled jaxlib not installed`); installing
`jax[cuda12]==0.10.1` for the RTX 4060.

**Op: scaffold docs.** Wrote `README.md`, `CLAUDE.md` (defers to root), `00-codon-context.md`,
`synthesis/claims-ledger.md`, `replication/README.md`, this `log.md`.

**Finding (rep0, CPU):** upstream `pytest tests/` → **49 passed in 15.4 s** on CPU — DWE encoding and
energy-equivalence machinery validated. GPU confirmation pending CUDA install.

---

## 2026-06-20 — Phase 1: rep0 / rep1 / rep3 (CPU)

**rep0 (env + tests).** Upstream `pytest` 49/49 (CPU). GPU: `jax[cuda12]==0.10.1` install stalled while
linking ~16 GB of CUDA wheels (venv lock blocking other runs); killed it and proceeded on the validated
CPU env (jax 0.10.1) for the hardware-independent quality runs — GPU to be restored (warm cache) for
rep3's wall-clock measurement. DWE correctness → `[reproduced]`.

**rep1 (verify + smoke).** `problem.py` spike → L=1273, **N=3147** (avg 2.472), K-dist
{1:26, 2:508, 3:76, 4:414, 6:249}. N=3147 → `[reproduced]` (the `potts_to_ising.md` "~2610" is a wrong
hand-estimate). **Discrepancy surfaced:** the GA's hardcoded spike copy differs from `problem.py` at
**position 717 (V vs F)** → GA N=3145; GA/canonical use F (UniProt P0DTC2), `problem.py` uses V; the
methods optimize a protein differing at 1/1273 residues → `[discrepant]` (minor, bounded). A full-seq
Ising at 1/10 scale ran in 45 s (CPU), final 245.9±1.0 / best 243.5 ≈ paper standard Ising — pipeline
validated end-to-end.

**rep3 (energy arithmetic, zero-compute).** `energy_audit.py` reproduces **every** Table-3/S2/S3 value
(82 nJ, 0.84 nJ; idealised 13 µJ/20 mJ/59 mJ; measured 245 mJ/84 J/21 J) and the full ratio column
(160×…10⁹×); reconciled `energy_comparison.py` (all-chains 256 nJ vs per-chain 0.84 nJ = factor n_chains;
73 vs ~100 FLOPs/position). B-GPU.1 → `[reproduced]`; B-TSU → `[model-audited]`. Measured-on-our-RTX
wall-clock pending GPU restore.

**rep2 (quality = Table 2).** Launched on CPU (background): paper-exact configs (Tables S4–S6), both
settings, all 3 methods, 512 chains.

**rep4 (adaptive-GC stability = Fig S1).** `gc_stability.py` reproduces the paper's closed-loop analysis
on the real codon GC response (near-exact): **direct** rule → period-2 cycle ρ∈{0.273,0.638},
λ∈{−7.25,+11.91}, flip 1.00, |ρ−0.5|=0.188; **adaptive** → ρ→0.501, λ→−0.016, |ρ−0.5|=0.0043; threshold
transition at **k≈1** (w_GC≈1910). GC-stability → `[reproduced]`.

---

## 2026-06-21 — Phase 1 complete: GPU restore + rep2 GA + rep3 measured

**GPU restore.** Re-installed `jax[cuda12]==0.10.1` (cache warm; ~12 min preparing the NVIDIA wheels incl.
nvshmem/nccl). Runtime check first failed (`Unable to load cuSPARSE`); fixed by exporting
`LD_LIBRARY_PATH` to the venv's `nvidia/*/lib` dirs → `jax.devices() == [CudaDevice(id=0)]` (RTX 4060
Laptop). The CPU samplers (Potts/Ising, rep2) had already finished; the GA was killed on CPU and re-run
on GPU (user direction).

**rep2 GA (GPU).** `run_spike.py` both settings, ~24 s each (vs CPU >30 min, identical — deterministic):
GA std **234.82±0.41 / 233.92** (paper 234.8±0.4/233.9); GA hard **446.38±0.99 / 444.38**
(paper 446.4±1.0/444.4). Scoring verified `== SeqScorer` (PASS).

**rep2 verdict — Table 2 fully reproduced.** All 6 cells within ±0.1% of the paper; 3-method spread
**3.61% (std) / 1.70% (hard)** ≤ ~4%. A.1/A.2/A.3 → `[reproduced]`. (Potts 234.55/445.26, Ising
243.01/452.83, GA 234.82/446.38.)

**rep3 measured (GPU, RTX 4060 Laptop, TDP 80/140 W).** `measure_gpu.py`: Potts 8.1 ms, Ising 4.63 s; GA
24.2 s (from run_spike). Energies (×140 W): 1.14 J / 648 J / 3.39 kJ. **measured ≫ idealised by 4–5
orders** (the paper's central point reproduces, even more strongly on a laptop GPU); absolute numbers
higher than the paper's 3090/4080 figures (slower HW + real full runs + host loop) — which *widens* the
TSU advantage: TSU(82 nJ) vs our Ising(648 J) ≈ **7.9×10⁹×** (top of the 10⁵–10⁹ band). B-GPU.2 →
`[reproduced]` (methodology+direction); B-TSU stays `[model-audited]` (no chip exists).

**Phase-1 conclusion:** the paper reproduces. Claim A fully; Claim B's GPU side reproduced + TSU side
model-grounded (honest projection, never run on a TSU); GC-stability + DWE + N=3147 reproduced; one minor
bounded discrepancy (GA spike residue 717 V/F). Phase-2 bridge candidates stubbed in
`synthesis/codon-bridge.md` (deferred — decide which to pursue).

## 2026-06-21 — Phase 2 started: codon↔methodology correlation analysis

**Op.** Answered the Phase-2 question (can a Gibbs-family algorithm change, guided by the parent project's methodology,
reach paper-quality at lower energy than the paper claims?). Built from a 22-agent analysis (extract codon
paper math + codon code ground-truth + the parent project's methodology + parent project experiment findings → 8-candidate correlation
map → two adversarial lenses/candidate → rank), then re-verified each load-bearing number against source
files.

**Files touched.** `synthesis/codon-bridge.md` (STUB → full Phase-2 correlation analysis);
`phase2/exp1-ising-sweep-ablation/pre-commitment.md` (new); `00-codon-context.md` (Phase-2 scope:
deferred → started); this log.

**Key finding.** All 8 *literal/predictive* methodology→codon bridges refuted (`pt-ising-hard` untested-on-codon
/ deferred, **not** energy-refuted). The `Q`/ESS transfer is a **category error** for fixed-weight
SA→argmin optimization (`ising_model.py:322` `n_samples=1`; `ising_main.py:175` argmin) — no estimator, no
averaging window, no training gradient; mixing/gap/barrier machinery transfers only **per frozen rung**
(full run is time-inhomogeneous + adaptive-GC state-dependent). The chip-vs-GPU **10⁵–10⁹× ratio is
K-invariant** (exact for chip + idealised-FLOP; measured GPU carries a non-K-linear overhead floor). The
**only surviving lever** is an independent **empirical Ising sweep-budget ablation** (is the hand-set
2000/4000 sweeps/step over-provisioned vs an in-harness parity band?) — energy is linear in K, so a verified
cut is a real absolute-energy win on the GPU now + a proportional model-audited chip win, at zero quality
cost; it does **not** widen the ratio. Filed as `phase2/exp1-ising-sweep-ablation/` (tier zero-compute →
smoke → GPU; held-out seeds {1,7} required for any strong-pass). Verdict pending the run.

**Corrections caught in review (verified against files).** best-of-512 is **1.02%/0.81%** below the mean
(240.54/243.01, 449.17/452.83), not 0.26% (=hard chain CoV); exp14's 2.42× is compute-normalized small-RBM
that **moves no tag** (R6≥3 gives 2.12× and passes → "R≥3 loses" is not a theorem); cross-method spread
(1.70/3.61%) does **not** diagnose sampler metastability; Ising-vs-Potts idealised-FLOP gap ≈ **1.5×10³**
(2e9/1.3e6), distinct from the ~100× chip-energy ratio (82/0.84 nJ); measured-GPU energy must be
**re-benchmarked** per config (no 648/c extrapolation).

## 2026-06-21 — Phase 2 exp1 RAN: Ising sweep-budget ablation → ~2× OVER-PROVISIONED

**Op.** EXPERIMENT — ran the frozen `phase2/exp1-ising-sweep-ablation/` (zero-compute → smoke → GPU). GPU
restored on the RTX 4060 Laptop via a bundled-CUDA `LD_LIBRARY_PATH` shim (`harness/gpu_env.sh`) — the
cuda12 plugin's cuSPARSE check fails against system CUDA 13.2 and silently falls back to CPU without it.

**Result (`conjectured`-measured, by analogy — NOT an ESS=γK/2 validation, NOT `solid`).** The paper's
hand-set Ising/DWE `steps_per_sample` (2000 std / 4000 hard) is **~2× over-provisioned** at the Table-2
parity band. Parity floor (per-chain final-energy mean within baseline σ AND best within ±0.5%, matched
per-seed, on seed 42 + held-out {1,7}): **std `steps=1000` / hard `steps=2000`, `c = 2.00×` both.**
**STD = STRONG PASS** (P2.1 `≤1000` + P2.2); **HARD = ≥2× cut** (1000 fails on the mean gate, all seeds —
the narrowest call). Contemporaneous matched-seed baselines reproduce rep2 (243.0±0.85 / 452.8±1.1) to
±0.02. Degradation strictly monotone (no hard-cliff). 33 grid runs (512 ch) + 11 timing configs + 5 smoke.

**Energy.** Chip `K·N·E_cell` and idealised-GPU (FLOPs/peak·TDP) **halve exactly** at the floor (std
81.8→40.9 nJ / 19.7→9.83 mJ; hard 163.6→81.8 nJ / 39.3→19.7 mJ — K-linear). **Measured GPU 1.93× / 1.94×**
(std 649→336 J; hard 1298→669 J; wall×140 W, re-benchmarked per config, *not* 648/c — overhead floor:
naive 648/2 under-counts by 3.6%). std@2000 measured 4.637 s/649 J cross-checks rep3's 4.63 s/648 J.
Ratio-invariant (P0.3, bit-identical at every c) → **extends the algorithmic factor, does not widen the
chip-vs-GPU ratio.** Chip stays `[model-audited]` (E_cell from DTM arXiv:2510.23972; no codon TSU).

**Verification.** Blind-recomputed by 3 independent adversarial verifiers (parity / energy / discipline,
workflow `wf_cbec55cf-3d1`), bypassing `summarize_sweep.py` — **0 fundamental issues**, GO. 3 minor nits
folded into the report (std SeqScorer==best rises +0.25–0.46% at floor → surfaced not buried; `2.00×` is
the chip/algorithmic axis not measured-GPU; hard 1000→2000 is the tightest boundary).

**Honesty bound.** Bounds the **tested grid**, not the budget in general (SA need not be monotone in
sweeps; here it was). Files: `phase2/exp1-ising-sweep-ablation/report.md` (NEW) + `harness/*` (NEW;
`runs/` gitignored), `synthesis/claims-ledger.md` (Phase-2 row), `synthesis/codon-bridge.md`
(candidate #1 + surviving-result + ranked-plan #1), this log.

---

## 2026-07-05 — Extracted to standalone repo `thermodynamic-codon-optimization`

**Op: repo extraction + GitHub publish.** Split `codon-optimization/` out of the `thermodynamic-codon`
monorepo into its own standalone git repo via `git subtree split --prefix=codon-optimization`. The 4
codon commits are **preserved** (SHAs rewritten to `a178a23…d85428e` from the monorepo's
`cae4c91…958b546`; pre-extraction SHAs no longer resolve here). Pushed to GitHub
`sanaxr0001-tech/thermodynamic-codon-optimization` (**public**).

**Third-party safety.** The 5.4 GB GPL-v3 `upstream/` clone (`codon_opt` @ `7c77179`) was **never
tracked** in the monorepo and did **not** transfer. Added a **repo-local `.gitignore`** (the ignore
rules previously lived in the monorepo root) guarding `upstream/`, `.venv*/`, `**/runs/`, `**/logs/`,
`**/wandb/`, `**/*_smoke*.json`, `__pycache__/`, editor/OS files, `.claude/settings.local.json`. Verified
post-push: 47 tracked files transferred, **0** `upstream/`/venv/pyc leaks, no secrets in tracked files.

**Cross-ref discipline.** The parent methodology project is now **external**. Added a
**standalone-repo note** to `CLAUDE.md` + `README.md` + the discipline paragraph of
`synthesis/codon-bridge.md`: all `../…`/`../../…` links to parent-project root material (the parent
project's synthesis, experiments, literature, and log notes) are now **provenance citations**, not
navigable paths — mirroring the parent project's own 2026-06-13 extraction from the QML monorepo. Intra-repo links
still resolve. **No claim-status/replication tags moved; no vendored source-paper snapshot (arXiv:2606.17327) or prior `log.md` content
altered** (append-only + immutable-raw discipline preserved). The origin monorepo is left untouched — its
`codon-optimization/` subtree remains in place.
