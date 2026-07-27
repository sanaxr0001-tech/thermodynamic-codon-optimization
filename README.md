# thermodynamic-codon-optimization

**Scope:** Independent replication + audit — not new research, not a hardware benchmark on real
thermodynamic silicon (none exists yet). A **companion project** to a private methodology project (now
external; extracted to its own repo 2026-07-05), reusing its conventions: pre-commitment+report
experiments, claim-status discipline, append-only `log.md`, no `Co-Authored-By`.

This repo replicates and audits **Jelinčič & Walker, *Energy-efficient Codon Optimization on
Thermodynamic Hardware*** ([arXiv:2606.17327v1](https://arxiv.org/abs/2606.17327)) — running the
paper's own released code, at paper-exact configs, on consumer hardware we actually have.

---

## Verdict

> **The paper reproduces.** All three optimization methods (Potts, Ising/DWE, genetic algorithm) land
> within ±0.1% of the paper's Table 2 on our own RTX 4060 Laptop GPU. The claimed **10⁵–10⁹× energy
> advantage** of a thermodynamic sampling unit (TSU) over a GPU checks out on the half that's checkable:
> the GPU wall-clock is measured directly on our card, and the ratio against the TSU's modeled energy
> still lands inside the paper's band — even wider, since our laptop GPU is less efficient than their
> desktop reference.

| Claim | Result | Status |
|---|---|---|
| **A** — quality parity (Potts / Ising-DWE / GA within ~4% of each other) | 6/6 Table-2 cells within ±0.1% of the paper; 3-method spread 3.6% (std) / 1.7% (hard) | `[reproduced]` |
| **B** — energy advantage (10⁵–10⁹× TSU vs GPU) | GPU-idealised arithmetic exact; measured on our RTX 4060 → TSU advantage ≈ 8×10⁹× (top of the paper's band). TSU side rests on a named, cited energy model — no chip exists to measure | GPU `[reproduced]` · TSU `[model-audited]` |
| Secondary — adaptive-GC controller stability (Fig S1) | direct rule → period-2 limit cycle (exact match); adaptive rule → stable at ρ≈0.5; threshold k≈1 | `[reproduced]` |

One bounded discrepancy, surfaced rather than smoothed over: the GA's hardcoded spike-protein copy
differs from the canonical sequence at residue 717 (V vs F) — 1 of 1273 residues (N=3145 vs N=3147).

Full itemized ledger: [`synthesis/claims-ledger.md`](synthesis/claims-ledger.md). Full narrative,
including the GPU-driver hiccups and env fixes along the way: [`log.md`](log.md).

---

## What this is (and isn't)

- **Is:** an independent, end-to-end check of whether the paper's two headline claims hold on our own
  hardware — not a re-statement of the paper's own numbers.
- **Isn't:** a hardware benchmark. No thermodynamic sampling unit exists to run this on; the energy
  advantage's TSU side is an **audited model estimate** (assumptions named, traced to its source), never
  upgraded to "measured."
- **Isn't:** a fork of the parent project's conventions — it **reuses** them (arXiv-id citations,
  pre-commitment+report experiments, claim-status discipline, append-only `log.md`, no
  `Co-Authored-By`).

## Replication-status vocabulary

Every claim in [`synthesis/claims-ledger.md`](synthesis/claims-ledger.md) carries exactly one of these
tags. They grade **our verification**, not the paper's correctness:

| Tag | Meaning |
|---|---|
| `[paper-claim]` | as stated in the paper; not yet checked here |
| `[reproduced]` | re-ran on our hardware and matched a pre-committed tolerance — cites the `repN/report.md` whose `pre-commitment.md` was filed before the run |
| `[model-audited]` | rests on an audited model/assumption (named) that **cannot be empirically measured here** — never upgraded to `[reproduced]` |
| `[discrepant]` / `[partial]` | checked and found a mismatch or only-partial match — surfaced, not buried |

## Layout

```
thermodynamic-codon-optimization/
├── 00-codon-context.md     central question + scope
├── log.md                  append-only ops record
├── pyproject.toml          documentation-only deps (nothing here is packaged/installed)
├── upstream/               GITIGNORED clone of codon_opt @ 7c77179 (GPL-v3 in qodon/; not committed)
├── replication/            rep0..rep4 — each a self-contained repN-slug/: pre-commitment.md +
│                           report.md + its own thin runner/analysis script(s) (no shared package;
│                           nothing here is reused across reps, so there's no separate harness/)
└── synthesis/
    └── claims-ledger.md    paper claims → status tags
```

## Quick start

```bash
# Clone the pinned upstream (third-party, GPL-v3 in qodon/ — never vendored, see .gitignore)
git clone https://github.com/extropic-ai/codon_opt upstream
cd upstream && git checkout 7c77179232ab423b100cb20bed5618b93988dd99 && uv sync

# Validate the encoding/sampler machinery via upstream's own test suite (rep0)
uv run --extra dev pytest tests/ -q

# Reproduce a zero-compute result — no GPU, no upstream/ import needed
cd .. && python replication/rep3-energy-audit/energy_audit.py
```

See [`replication/README.md`](replication/README.md) for the full rep0–rep4 roster, tier order, and
what each script needs on top of the above.

## Provenance

- **Paper:** arXiv:2606.17327v1 (q-bio.BM), Jelinčič & Walker, Extropic Corp.
- **Code:** `github.com/extropic-ai/codon_opt` @ `7c77179232ab423b100cb20bed5618b93988dd99`, on THRML + JAX.
- **DTM parent:** the energy model traces to arXiv:2510.23972 (App. E) — an upstream source; deferred
  to, not re-derived.
- **Hardware:** NVIDIA RTX 4060 Laptop GPU (8 GB) — same *class* as the paper's RTX-4080-Laptop Ising
  extrapolation; the *idealised* numbers are RTX-3090 spec arithmetic (reproducible regardless of card).

## Further reading

1. [`00-codon-context.md`](00-codon-context.md) — the central question, two-claim framing, and scope.
2. [`synthesis/claims-ledger.md`](synthesis/claims-ledger.md) — every paper claim, itemized, with a
   status tag and cited evidence.
3. [`replication/`](replication/) — the rep0–rep4 experiments themselves.
4. **The source paper** — read it on [arXiv:2606.17327](https://arxiv.org/abs/2606.17327); not
   redistributed here.

**Status:** Phase 1 complete — the paper reproduces.
