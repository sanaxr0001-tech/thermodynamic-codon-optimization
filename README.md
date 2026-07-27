# Codon Optimization — replication & analysis sub-project

A **downstream child** of the parent methodology project (now a separate **external** project — this
sub-project was extracted to its own repo on 2026-07-05). It replicates and
audits **Jelinčič & Walker, *Energy-efficient Codon Optimization on Thermodynamic Hardware*
(arXiv:2606.17327v1)**.

## Start here

1. [`00-codon-context.md`](00-codon-context.md) — central question, two-claim framing, scope.
2. [`synthesis/claims-ledger.md`](synthesis/claims-ledger.md) — the paper's claims + our verdicts.
3. **The source paper** — Jelinčič & Walker, *Energy-efficient Codon Optimization on Thermodynamic Hardware*
   ([arXiv:2606.17327](https://arxiv.org/abs/2606.17327)) — not redistributed here; read it on arXiv.
4. [`replication/`](replication/) — the rep0–rep4 experiments (each: `pre-commitment.md` + `report.md`).

## What this is (and isn't)

- **Is:** an independent check of whether the paper's two headline claims hold — (A) quality parity across
  Potts / Ising-DWE / GA; (B) the 10⁵–10⁹× TSU-vs-GPU energy advantage. We run the released code at
  paper-exact configs on our RTX, and **audit** the energy model (it is an *estimate*, not a measurement).
- **Isn't:** a fork of the parent project's conventions. It **reuses** them (citing sources by arXiv id, pre-commitment+report
  experiments, claim-status discipline, append-only `log.md`, no `Co-Authored-By`).

## Layout

```
codon-optimization/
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
- **DTM parent:** the energy model traces to arXiv:2510.23972 (App. E) — an upstream source; deferred to, not
  re-derived.

Status: **Phase 1 complete** — the paper reproduces (see `log.md` and [`synthesis/claims-ledger.md`](synthesis/claims-ledger.md)).
