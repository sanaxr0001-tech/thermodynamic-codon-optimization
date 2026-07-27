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
bounded discrepancy (GA spike residue 717 V/F).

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
**standalone-repo note** to `CLAUDE.md` + `README.md`: all `../…`/`../../…` links to parent-project root material (the parent
project's synthesis, experiments, literature, and log notes) are now **provenance citations**, not
navigable paths — mirroring the parent project's own 2026-06-13 extraction from the QML monorepo. Intra-repo links
still resolve. **No claim-status/replication tags moved; no vendored source-paper snapshot (arXiv:2606.17327) or prior `log.md` content
altered** (append-only + immutable-raw discipline preserved). The origin monorepo is left untouched — its
`codon-optimization/` subtree remains in place.

---

## 2026-07-27 — Public-showcase parity pass vs. the parent repo

**Op: reconcile README with reality + add doc-only `pyproject.toml`.** The parent project (now public
under its own scrub commit) was used as the structural exemplar. Checked file-by-file: the pre-commitment
+ report discipline, claim-status ledger, append-only `log.md`, and no-`Co-Authored-By` convention were
already deliberately reused (per this repo's own README) — no restructuring needed there.

Found one real drift: the root `README.md`'s `Layout` diagram listed a top-level `harness/` (+ implied
`tests/`) that was **never built** — each `replication/repN-*/` script is self-contained and nothing is
shared across reps (unlike the parent's genuinely-reused `harness/`/`src/`), so a real `harness/` split
would add code-path churn (the `parents[2]`-style upstream lookups in `verify_problem.py`,
`measure_gpu.py`, `gc_stability.py`, and `run_all.sh`'s `../../upstream` are depth-coupled to living
inside `replication/repN/`) for no reuse benefit. Fixed the diagram to describe what is actually there
instead of moving code to match a stale description.

Added `pyproject.toml` (documentation-only `dependencies = []`, mirroring the parent's own
"documentation only" pattern — no `[build-system]`/packaging section, since nothing here is installed):
records that the harness scripts need `numpy`/`matplotlib` directly and `jax==0.10.1` via `measure_gpu.py`
(inherited from `upstream/`'s own pin, since that script imports `upstream/`'s `problem.py`). Added a
`Quick start` block to `README.md` (clone-pin-`uv sync`-`pytest`, then one zero-compute harness script)
mirroring the parent's minimal runnable quick-start. No code moved; no tags/reports altered.

**Also fixed a stale status line:** `README.md`'s closing line said "Phase 1 in progress", contradicted
by this file's own 2026-06-21 entry and `synthesis/claims-ledger.md` (both say Phase 1 is complete and
the paper reproduces). Corrected to match.

---

## 2026-07-27 — README rewrite: lead with the verdict

**Op: front-load the headline result.** The prior README buried the actual finding (Phase 1 complete,
paper reproduces) below "Start here"/"What this is" framing — a visitor had to click through to
`synthesis/claims-ledger.md` to learn the study concluded anything. Restructured to match the parent
project's density: a `## Verdict` blockquote + a 3-row results table right after the scope line (quality
parity 6/6 cells within ±0.1%; energy advantage GPU-side reproduced ≈8×10⁹×, TSU-side model-audited;
GC-controller stability reproduced), all cited to `synthesis/claims-ledger.md`. Pulled the
replication-status tag vocabulary (`[reproduced]` / `[model-audited]` / `[discrepant]` / `[partial]` /
`[paper-claim]`) up from the ledger into its own README section, mirroring the parent's own
outcome-vocabulary table so the README is self-contained.

No numbers re-derived here — every figure in the new `Verdict` table and vocabulary section is quoted
directly from the existing `synthesis/claims-ledger.md` (itself unmodified) and `log.md`'s 2026-06-21
entry. `Layout`/`Quick start`/`Provenance` kept as fixed on 2026-07-27 (see above); folded the old
top-of-file "Start here" list into a `Further reading` section near the bottom now that the verdict
does the job of a hook.
