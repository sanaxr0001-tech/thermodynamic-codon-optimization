#!/usr/bin/env python3
"""rep1 (zero-compute) — verify the spike-protein sequence(s) and the Ising spin count N.

Checks:
  1. The Potts/Ising spike (problem.SPIKE_PROTEIN_SEQ) length L and Ising spin count
     N = sum(max(K_a - 1, 0)) — the paper claims L=1273, N=3147.
  2. The GA's own hardcoded spike copy (qodon/fast_ga/run_spike.py) — does it match the
     problem.py copy? (Agent flagged a residue difference, e.g. ...PTN[V|F]TIS...)
Run from anywhere: it puts upstream/ on sys.path.
"""
import pathlib
import re
import sys
from collections import Counter

UP = pathlib.Path(__file__).resolve().parents[2] / "upstream"
sys.path.insert(0, str(UP))

import problem  # noqa: E402
from problem import CODON_TABLE  # noqa: E402


def n_spins(seq: str) -> int:
    return sum(max(len(CODON_TABLE[a]) - 1, 0) for a in seq)


def k_distribution(seq: str) -> dict:
    return dict(sorted(Counter(len(CODON_TABLE[a]) for a in seq).items()))


prob_seq = problem.SPIKE_PROTEIN_SEQ.replace(" ", "").upper()
print(f"[problem.py]   L = {len(prob_seq)}   N_spins = {n_spins(prob_seq)}")
print(f"[problem.py]   K distribution = {k_distribution(prob_seq)}")

# Extract the GA's spike copy textually (no import side effects)
rs = (UP / "qodon" / "fast_ga" / "run_spike.py").read_text()
m = re.search(r"SPIKE_PROTEIN_SEQ\s*=\s*\((.*?)\)\.replace", rs, re.S)
ga_seq = "".join(re.findall(r'"([^"]*)"', m.group(1))).replace(" ", "").upper()
print(f"[GA run_spike] L = {len(ga_seq)}   N_spins = {n_spins(ga_seq)}")

print(f"identical(problem, GA) = {prob_seq == ga_seq}")
if prob_seq != ga_seq:
    print(f"  len match = {len(prob_seq) == len(ga_seq)}")
    if len(prob_seq) == len(ga_seq):
        diffs = [(i, a, b) for i, (a, b) in enumerate(zip(prob_seq, ga_seq)) if a != b]
        print(f"  total substitutions = {len(diffs)}; first 10 (pos, problem, GA) = {diffs[:10]}")

# Paper cross-check
print(f"PAPER claims: L=1273, N=3147, avg spins/pos=2.47")
print(f"problem.py: avg spins/pos = {n_spins(prob_seq)/len(prob_seq):.3f}")
