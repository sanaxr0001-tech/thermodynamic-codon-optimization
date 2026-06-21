#!/usr/bin/env python3
"""rep2 — aggregate the upstream run outputs into a reproduced-vs-paper Table 2.

Potts/Ising: read each run dir's results.json (convergence.final_energy_{mean,std} + best_energy).
GA: parse runs/ga.log for the two 'Mean score / Best score' blocks (Easy/Hard).
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
RUNS = HERE / "runs"

PAPER = {
    ("Potts", "standard"): (234.6, 0.2, 234.0),
    ("Ising", "standard"): (243.0, 0.8, 240.5),
    ("GA", "standard"): (234.8, 0.4, 233.9),
    ("Potts", "hard"): (445.2, 1.0, 444.0),
    ("Ising", "hard"): (452.8, 1.1, 449.2),
    ("GA", "hard"): (446.4, 1.0, 444.4),
}


def latest_run(prefix):
    cands = sorted(RUNS.glob(f"{prefix}_*"))
    cands = [c for c in cands if (c / "results.json").exists()]
    return cands[-1] if cands else None


def read_json(prefix):
    d = latest_run(prefix)
    if d is None:
        return None
    j = json.loads((d / "results.json").read_text())
    c = j["convergence"]
    return (c["final_energy_mean"], c["final_energy_std"], c["best_energy"])


def parse_ga(log):
    """Return {'standard': (mean,std,best), 'hard': (...)} from run_spike output."""
    txt = pathlib.Path(log).read_text() if pathlib.Path(log).exists() else ""
    out = {}
    # blocks are introduced by the label line; capture mean±std and best after each
    for setting, label in [("standard", "Easy (Fox)"), ("hard", "Hard params")]:
        m = re.search(re.escape(label) + r".*?Mean score:\s*([-\d.]+)\s*±\s*([-\d.]+).*?Best score:\s*([-\d.]+)", txt, re.S)
        if m:
            out[setting] = (float(m.group(1)), float(m.group(2)), float(m.group(3)))
    return out


def pct(rep, paper):
    return 100.0 * (rep - paper) / paper if paper else float("nan")


ga = parse_ga(RUNS / "ga.log")
got = {
    ("Potts", "standard"): read_json("potts_std"),
    ("Potts", "hard"): read_json("potts_hard"),
    ("Ising", "standard"): read_json("ising_std"),
    ("Ising", "hard"): read_json("ising_hard"),
    ("GA", "standard"): ga.get("standard"),
    ("GA", "hard"): ga.get("hard"),
}

print(f"{'method/setting':22s} {'reproduced (mean±std / best)':32s} {'paper (mean / best)':22s} {'Δmean%':>8s} {'Δbest%':>8s}")
print("-" * 100)
spreads = {}
for setting in ("standard", "hard"):
    means = {}
    for method in ("Potts", "Ising", "GA"):
        g = got[(method, setting)]
        p = PAPER[(method, setting)]
        key = f"{method}/{setting}"
        if g is None:
            print(f"{key:22s} {'(missing)':32s} {p[0]:.1f} / {p[2]:.1f}")
            continue
        means[method] = g[0]
        rep = f"{g[0]:.2f}±{g[1]:.2f} / {g[2]:.2f}"
        pap = f"{p[0]:.1f} / {p[2]:.1f}"
        print(f"{key:22s} {rep:32s} {pap:22s} {pct(g[0],p[0]):+8.1f} {pct(g[2],p[2]):+8.1f}")
    if len(means) == 3:
        lo, hi = min(means.values()), max(means.values())
        spreads[setting] = 100.0 * (hi - lo) / lo
        print(f"  → {setting} 3-method spread = {spreads[setting]:.2f}%  (paper claim: ≤ ~4%)")
    print()

print("Verdict inputs: Δmean%/Δbest% within ±5% → A.1/A.2 [reproduced]; spread ≤ ~4% → A.3 [reproduced].")
