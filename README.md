# Codon Optimization — replication & analysis sub-project

A **downstream child** of the Thermodynamic-Trainability wiki (now an **external** wiki — this
sub-project was extracted to its own repo on 2026-07-05; see the standalone-repo note in
[`CLAUDE.md`](CLAUDE.md)). It replicates and
audits **Jelinčič & Walker, *Energy-efficient Codon Optimization on Thermodynamic Hardware*
(arXiv:2606.17327v1)**, then — Phase 2, deferred — uses the wiki's own machinery to analyze the codon
sampler.

## Start here

1. [`00-codon-context.md`](00-codon-context.md) — central question, two-claim framing, scope.
2. [`synthesis/claims-ledger.md`](synthesis/claims-ledger.md) — the paper's claims + our verdicts.
3. [`raw/paper-extraction.md`](raw/paper-extraction.md) — full paper rendering (text, all tables, figure
   inventory, references). Byte-exact sources in [`raw/`](raw/) (`README.md` has provenance + sha256).
4. [`replication/`](replication/) — the rep0–rep4 experiments (each: `pre-commitment.md` + `report.md`).

## What this is (and isn't)

- **Is:** an independent check of whether the paper's two headline claims hold — (A) quality parity across
  Potts / Ising-DWE / GA; (B) the 10⁵–10⁹× TSU-vs-GPU energy advantage. We run the released code at
  paper-exact configs on our RTX, and **audit** the energy model (it is an *estimate*, not a measurement).
- **Isn't:** a fork of the wiki's conventions. It **reuses** them (immutable `raw/`, pre-commitment+report
  experiments, claim-status discipline, append-only `log.md`, no `Co-Authored-By`). See
  [`CLAUDE.md`](CLAUDE.md).

## Layout

```
codon-optimization/
├── 00-codon-context.md     central question + scope
├── CLAUDE.md               operating rules (defers to root CLAUDE.md)
├── log.md                  append-only ops record
├── raw/                    IMMUTABLE snapshot: paper PDF, main/supplement.tex, refs.bib, images/, extraction
├── upstream/               GITIGNORED clone of codon_opt @ 7c77179 (GPL-v3 in qodon/; not committed)
├── harness/                OUR code: thin run wrappers, energy-audit, plotting (+ tests/)
├── replication/            rep0..rep4 (pre-commitment.md + report.md each)
└── synthesis/
    ├── claims-ledger.md    paper claims → status tags
    └── codon-wiki-bridge.md  (Phase-2 stub) candidate uses of wiki machinery
```

## Provenance

- **Paper:** arXiv:2606.17327v1 (q-bio.BM), Jelinčič & Walker, Extropic Corp.
- **Code:** `github.com/extropic-ai/codon_opt` @ `7c77179232ab423b100cb20bed5618b93988dd99`, on THRML + JAX.
- **DTM parent:** the energy model traces to arXiv:2510.23972 (App. E) — a wiki parent; deferred to, not
  re-derived.

Status: **Phase 1 in progress** (see `log.md` and the claims ledger).
