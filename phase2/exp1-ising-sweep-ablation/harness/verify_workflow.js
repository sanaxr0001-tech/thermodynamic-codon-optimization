export const meta = {
  name: 'exp1-ising-ablation-verify',
  description: 'Adversarially verify the Ising sweep-ablation verdict: blind parity recompute + energy audit + claim discipline',
  phases: [
    { title: 'Verify', detail: '3 independent adversarial verifiers (parity / energy / discipline)' },
    { title: 'Synthesize', detail: 'reconcile verdicts, flag any fundamental issue' },
  ],
}

const EXP = '/home/prasanna/projects/thermodynamic-codon/codon-optimization/phase2/exp1-ising-sweep-ablation'
const ROOT = '/home/prasanna/projects/thermodynamic-codon/codon-optimization'

const VERDICT_SCHEMA = {
  type: 'object',
  additionalProperties: false,
  required: ['agrees', 'severity', 'findings', 'summary'],
  properties: {
    agrees: { type: 'boolean', description: 'Does the independent check confirm the reported verdict?' },
    severity: { type: 'string', enum: ['none', 'minor', 'fundamental'],
      description: 'none = fully confirms; minor = wording/precision nit; fundamental = a load-bearing claim is wrong' },
    recomputed: { type: 'string', description: 'The key numbers you independently recomputed (verbatim values).' },
    findings: { type: 'array', items: { type: 'string' }, description: 'Specific discrepancies or confirmations, each with a number/locator.' },
    summary: { type: 'string', description: 'One-paragraph adversarial verdict.' },
  },
}

const REPORTED = `
REPORTED VERDICT (verify adversarially — try to FALSIFY it):
- STD: contemporaneous baseline steps=2000 mean ~243.0±0.85 (per seed). Parity FLOOR = steps=1000 (c=2.00x):
  passes P2.1 on seeds 42 AND held-out {1,7}. steps=1500 also passes; steps=750 FAILS (mean exceeds baseline sigma on all seeds).
  -> STRONG PASS (std c>=2x, floor<=1000).
- HARD: baseline steps=4000 mean ~452.8±1.1. Parity FLOOR = steps=2000 (c=2.00x): passes on 42 AND {1,7}.
  steps=3000 also passes; steps=1000 FAILS. -> >=2x cut.
- P2.1 criterion: a candidate PASSES at seed s iff |mean_c - mean_base(s)| <= std_base(s) AND |best_c - best_base(s)| <= 0.005*|best_base(s)|, matched per-seed.
- Degradation is monotone in steps (no hard-cliff).
`

phase('Verify')

const tasks = [
  {
    label: 'verify:parity',
    prompt: `You are an adversarial verifier. BLINDLY recompute the Ising sweep-ablation parity floor from the RAW run outputs — do NOT trust or read harness/summarize_sweep.py; read the data yourself.

DATA: ${EXP}/runs/ contains run dirs named is_<setting>_c512_s<STEPS>_seed<SEED>_<timestamp>/ each with results.json. The parity metric is results.json["convergence"]["final_energy_mean"] (primary), ["final_energy_std"], and ["best_energy"]. steps/seed are in results.json["sampling"].

TASK: For setting in {std, hard} and seed in {42,1,7}: read every config's results.json. The contemporaneous baseline at a seed is steps=2000 (std) / steps=4000 (hard) AT THE SAME SEED. Apply P2.1: candidate at steps S PASSES at seed s iff |mean_S - mean_base(s)| <= std_base(s) AND |best_S - best_base(s)| <= 0.005*|best_base(s)|. The parity FLOOR for a setting = the SMALLEST steps that passes on ALL THREE seeds.

ADVERSARIAL: Is the reported floor (std=1000, hard=2000, both c=2x) correct? Specifically try to break it: (a) does any config BELOW the floor pass on even one seed? (b) does the floor config actually pass on all three seeds (not just seed 42)? (c) is the monotonicity claim true, or is there a non-monotone mean anywhere? Report the exact mean/std/best you read for the floor and the adjacent configs (one step below and the baseline). Use a Bash python one-liner to parse JSON if helpful (python3 available). ${REPORTED}`,
  },
  {
    label: 'verify:energy',
    prompt: `You are an adversarial verifier of the ENERGY accounting for the Ising sweep-ablation.

FILES: ${EXP}/harness/tier0_energy.py (Tier-0 arithmetic), ${EXP}/runs/sampler_timing.json (measured-GPU per-config wall), ${ROOT}/replication/rep3-energy-audit/energy_audit.py + report.md (the rep3 baseline this extends), ${EXP}/pre-commitment.md (P0.1-P0.3, P2.3).

TASK & ADVERSARIAL CHECKS:
1. Re-derive P0.1 from scratch: std K=2e4 sweeps x 3147 spins x 1.3e-15 J =? 81.8 nJ; hard K=4e4 => 163.6 nJ. Confirm or refute the arithmetic and that hard = 2x std (K-linear). Run tier0_energy.py and confirm its assertions pass.
2. P0.3 ratio-invariance: confirm that chip energy and idealised-FLOP GPU energy are BOTH exactly 1/c under a c-fold sweep cut, so their RATIO is c-invariant, and the win is ABSOLUTE-energy only (does NOT widen the chip-vs-GPU ratio). Is this claim correct?
3. Measured GPU (sampler_timing.json): is the measured wall sub-linear in steps (i.e. measured cut < ideal c due to a fixed overhead floor)? Compute std floor cut = timed(2000)/timed(1000) and hard floor cut = timed(4000)/timed(2000); compare to ideal 2.0x. Confirm the pre-commitment's instruction NOT to extrapolate 648/c is respected (each config re-benchmarked). Cross-check std@2000 measured wall vs rep3's 4.63s/648J.
4. Flag any over-claim: is the energy win correctly scoped as absolute-only, with chip numbers model-audited (E_cell from DTM) not measured? Use python3 via Bash to read the JSON.${REPORTED}`,
  },
  {
    label: 'verify:discipline',
    prompt: `You are an adversarial verifier of CLAIM-STATUS DISCIPLINE for the Ising sweep-ablation (Phase-2 codon).

FILES: ${EXP}/pre-commitment.md (the binding pre-commitment — HONESTY PREAMBLE, P2.1, P2.2, WHAT COUNTS AS BEATS THE PAPER), ${ROOT}/synthesis/codon-wiki-bridge.md (candidate #1 framing), ${ROOT}/synthesis/claims-ledger.md (tag definitions), ${ROOT}/CLAUDE.md + ${ROOT}/../CLAUDE.md (claim-status discipline).

TASK & ADVERSARIAL CHECKS:
1. The pre-commitment's HONESTY PREAMBLE insists this is NOT an ESS=gammaK/2 prediction (Ising is SA->argmin, no averaging window) and that a pass moves only a 'conjectured'-tagged MEASURED claim by ANALOGY, never a 'solid' one. Does the reported STRONG-PASS verdict respect this? Would tagging it [reproduced]-analogy/conjectured-measured (NOT solid, NOT an ESS validation) be correct?
2. P2.2 SeqScorer cross-check: at the std floor (steps=1000) SeqScorer == best energy and is within +-0.5% of baseline best; at the hard floor (steps=2000) SeqScorer ~ flat vs baseline. Does P2.2 ("selected-chain SeqScorer does not regress") hold, given std SeqScorer rises ~+0.25-0.46% (within the +-0.5% band)? Is calling this 'holds within tolerance' honest, or should the small std regression be surfaced more prominently?
3. 'WHAT COUNTS AS BEATS THE PAPER': strong pass requires std P2.1 at steps<=1000 on seed 42 AND {1,7} AND P2.2. Is the strong-pass label warranted? Is the hard c=2x correctly NOT called a 'strong pass' under the std-specific wording, but reported as a >=2x cut?
4. Matched-seed discipline: was the baseline run at EVERY evaluated seed (not cross-compared to rep2)? Is rep2 used only as a cross-check?
Flag any place the verdict over-reaches beyond what the pre-commitment authorizes.${REPORTED}`,
  },
]

const verdicts = await parallel(tasks.map(t => () =>
  agent(t.prompt, { label: t.label, phase: 'Verify', schema: VERDICT_SCHEMA })
))

phase('Synthesize')
const labeled = tasks.map((t, i) => ({ check: t.label, ...(verdicts[i] || { agrees: null, severity: 'fundamental', summary: 'agent died' }) }))
const fundamental = labeled.filter(v => v.severity === 'fundamental')
const disagreed = labeled.filter(v => v.agrees === false)

const synth = await agent(
  `Synthesize these three independent adversarial verifications of the Ising sweep-ablation verdict into a final go/no-go. ` +
  `Each verifier returned {agrees, severity, recomputed, findings, summary}. Here they are as JSON:\n` +
  JSON.stringify(labeled, null, 2) +
  `\n\nDecide: (1) Is the STD STRONG-PASS (floor=1000, c=2x, all seeds) confirmed? (2) Is the HARD >=2x cut (floor=2000) confirmed? ` +
  `(3) Are the energy claims (absolute-only, ratio-invariant, model-audited chip) sound? (4) Is the conjectured/analogy claim-discipline respected? ` +
  `List any fundamental issue that must change the report, and any minor nit worth a sentence. Be concise and decisive.`,
  { label: 'synthesize', phase: 'Synthesize' }
)

return { labeled, fundamental_count: fundamental.length, disagreed_count: disagreed.length, synthesis: synth }
