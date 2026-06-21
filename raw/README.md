# `raw/` — immutable source snapshot (Codon Optimization sub-project)

**Do not modify any file in this directory.** This mirrors the wiki's `raw/` convention: these are
frozen, content-hashed source snapshots. Provenance below.

## The paper

- **Title:** *Energy-efficient Codon Optimization on Thermodynamic Hardware*
- **Authors:** Andraž Jelinčič, Ross C. Walker (Extropic Corp., Boston, MA)
- **arXiv:** [2606.17327](https://arxiv.org/abs/2606.17327)  **v1**, submitted 2026-06-15
  (arXiv metadata shows an *updated 2026-06-17*; we snapshot/replicate **v1**, the locally provided PDF).
- **Categories:** q-bio.BM (primary), cs.AR, cs.ET, cs.NE
- **Corresponding:** andraz@extropic.ai

> Load-bearing self-citation: `jelincic2025dtm` = **arXiv:2510.23972** ("An efficient probabilistic
> hardware architecture for diffusion-like models", the **DTM paper**). It supplies the TSU energy
> model (`E_cell ≈ 1.3 fJ`, App. E) and the THRML library. The DTM paper is a **parent of this wiki**
> (`extropic-research`); we cite it by arXiv id and defer to the parent rather than re-deriving.

## The code

- **Repo:** `https://github.com/extropic-ai/codon_opt`
- **Pinned commit (replicated against):** `7c77179232ab423b100cb20bed5618b93988dd99`
  ("initial", 2026-06-10), cloned 2026-06-20.
- **Built on:** THRML (`github.com/extropic-ai/thrml`, installed from GitHub) + JAX.
- **License:** open-source; **the GA baseline `qodon/` retains GNU GPL-v3** from Fox et al. (2021).
  The clone lives at `codon-optimization/upstream/` and is **gitignored** — it is *not* committed into
  this wiki's history. Re-obtain it via the pinned SHA above.

## File inventory + sha256

| File | What it is | sha256 |
|------|-----------|--------|
| `Jelincic_2026_CodonOptimization.pdf` | the arXiv v1 combined PDF (source of record) | `81b73f3b…0066f9` |
| `main.tex` | authoritative LaTeX source — main text | `6115a20d…41da66` |
| `supplement.tex` | authoritative LaTeX source — Supplementary Notes 1–4 | `32b13bc3…3d9a8` (…cef3d9a8) |
| `main.pdf` | repo-compiled main text PDF | `1509a76b…54dd2` |
| `supplement.pdf` | repo-compiled supplement PDF | `5660ee28…bf43f` |
| `refs.bib` | the 19-entry bibliography | `25bcb7e6…39d9a3f4d70` |
| `images/fig1_combined.pdf` | Figure 1 source | `d4b2238e…400b` |
| `images/energy_comparison.pdf` | Figure 2 source | `fd09994f…cbab` |
| `images/fig3_combined.pdf` | Figure 3 source | `4160e4a9…4319` |
| `images/gc_true_oscillation.pdf` | Figure S1 source | `d3fbf413…b4b8d1be2a277` |
| `paper-extraction.md` | full text + tables + figure inventory (our rendering) | — |

(Full hashes are in this repo's `log.md` Phase-0 ingest entry; truncated here for readability.)

## Figure inventory (rendered images)

The arXiv v1 HTML renders the three main-text figures as PNGs (captions in `paper-extraction.md`):

- **Figure 1** (`fig1_combined`): thermodynamic-computing overview — (a) prototype chip photo,
  (b) TSU schematic, (c) energy-landscape escape. → https://arxiv.org/html/2606.17327v1/x1.png
- **Figure 2** (`energy_comparison`): energy comparison bar chart (~10 orders of magnitude).
  → https://arxiv.org/html/2606.17327v1/x2.png
- **Figure 3** (`fig3_combined`): codons → Ising spins (problem / Potts+DWE / full Ising graph).
  → https://arxiv.org/html/2606.17327v1/x3.png
- **Figure S1** (`gc_true_oscillation`, supplement): direct-rule GC period-2 instability (4 panels).
  Vendored source: `images/gc_true_oscillation.pdf`.
