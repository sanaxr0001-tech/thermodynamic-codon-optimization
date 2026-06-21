# Codon ↔ wiki bridge — Phase-2 candidates (STUB, not started)

Phase-2 scope was deferred ("decide after replication"). This is a **non-binding menu** of one-way uses of
the wiki's machinery on the codon sampler — candidates only; each needs its own pre-commitment before it
becomes work. Mirrors the wiki's EXPLORATION discipline: nothing here is a claim until promoted with a
locator'd finding. **One-way:** these reference the wiki's `../../synthesis/` & `../../experiments/`
(downstream → upstream); the wiki root never references this.

## Framing (what bridges, and what only bridges by analogy)

The codon problem shares the wiki's **substrate** — block-Gibbs on a sparse Ising/Potts graph, simulated
annealing, mixing — but it is **optimization/sampling at fixed weights**, not EBM/DTM **training**. So:
- **Mixing / spectral-gap / barrier machinery transfers literally** (it's about a Gibbs kernel; the codon
  annealer *is* one).
- **The `Q` "trainability" spine transfers only by analogy** (`Q` is a gradient-SNR/training quantity;
  codon opt has no training gradient). The analogy is budget-vs-gap, not a literal `Q`.

## Candidate bridges

1. **DWE "P-independent mixing" vs the wiki's barrier-conductance** *(strongest fit)*
   The paper claims (Supp Note 1, Eq S21) the domain wall mixes independently of the penalty `P` (the two
   ferromagnetic contributions cancel → field = b_i). The wiki's **Cheeger / barrier-conductance**
   diagnostic (`../../experiments/exp7-barrier-conductance/`, `../../synthesis/barrier-conductance.md`)
   directly measures barrier-crossing conductance of a Gibbs kernel. *Candidate test:* build the codon
   Ising kernel at fixed (β, P), measure conductance vs P — does it stay flat (validating the claim) or
   degrade? Reuses `exp7`'s `pilot.py` machinery.

2. **Spectral gap γ of the codon annealer across the schedule**
   Reuse `../../experiments/exp1-exact-diag/` and `../../experiments/exp5-gap-vs-multimodality/`
   (exact γ from the reversible Gibbs spectrum) on small codon instances (few positions) to see how γ
   collapses as β rises / weights harden — and whether the **hard** setting (balanced terms) induces a
   metastable bottleneck (Bovier–den Hollander, `../../03-literature/bovier-den-hollander-2015-metastability.md`).

3. **Parallel tempering on the hard-weight codon problem**
   The wiki's PT kernels (`../../experiments/exp12-pt-vs-psym/pt_kernel.py`, exp15/exp18) on the hard
   setting (the metastable regime) — does PT beat single-chain SA at fixed sweep budget? The paper uses
   plain SA; PT is the natural wiki-side accelerator to test.

4. **Annealing-budget as a `Q`-style three-factor story** *(analogy)*
   Recast "does the annealer reach a good solution in K sweeps" through the spine's
   (`../../synthesis/trainability-theorem.md`) three-plateau lens: gap γ(β), a signal/variance ratio R,
   and budget K. Not a literal `Q` (no gradient), but the **budget-starvation** mechanism is shared and
   may give a predictive "how many sweeps are enough" estimate.

## Next step

After the replication verdict is filed (claims-ledger), pick **one** candidate (1 is the cleanest, most
literal fit), write a `synthesis/` analysis + an `experiments/`-style pre-commitment, and proceed under
the wiki's claim-status discipline.
