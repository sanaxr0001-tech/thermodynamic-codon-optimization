#!/usr/bin/env python3
"""Analyze the Ising sweep-ablation grid -> P2.1 parity floor, P2.2 SeqScorer, P2.3 energy.

Reads runs/is_<setting>_c<chains>_s<steps>_seed<seed>_<ts>/{results.json,run_log_*.txt}, groups by
(setting, n_chains, seed), and applies the pre-commitment pass criteria against the CONTEMPORANEOUS,
MATCHED-SEED baseline (steps==2000 std / 4000 hard at the SAME seed):

  P2.1 candidate PASSES at seed s  iff  |mean_c - mean_base(s)| <= std_base(s)
                                   AND  |best_c - best_base(s)| <= 0.005*|best_base(s)|.
  parity FLOOR = smallest steps passing on seed 42 AND on held-out seeds {1,7} (all required).

Optionally merges runs/sampler_timing.json for the measured-GPU energy axis (P2.3.ii).
Pure analysis, no GPU. Usage:  python harness/summarize_sweep.py [--chains 512]
"""
import argparse
import glob
import json
import pathlib
import re

EXP = pathlib.Path(__file__).resolve().parents[1]
RUNS = EXP / "runs"

BASE_STEPS = {"std": 2000, "hard": 4000}
# rep2 cross-check targets (NOT the parity gate — the contemporaneous baseline is).
REP2 = {"std": dict(mean=243.01, std=0.84, best=240.54),
        "hard": dict(mean=452.83, std=1.09, best=449.17)}
BEST_TOL = 0.005   # +-0.5% on best (P2.1)


def latest(setting, chains, steps, seed):
    pat = str(RUNS / f"is_{setting}_c{chains}_s{steps:05d}_seed{seed}_*")
    cands = [c for c in sorted(glob.glob(pat)) if pathlib.Path(c, "results.json").exists()]
    return pathlib.Path(cands[-1]) if cands else None


def read_run(d):
    j = json.loads((d / "results.json").read_text())
    c = j["convergence"]
    rec = dict(mean=c["final_energy_mean"], std=c["final_energy_std"], best=c["best_energy"],
               steps=j["sampling"]["steps_per_sample"], seed=j["sampling"]["seed"],
               chains=j["sampling"]["n_chains"])
    logs = sorted(d.glob("run_log_*.txt"))
    rec["seqscorer"] = None
    rec["gc"] = None
    if logs:
        t = logs[-1].read_text()
        m = re.search(r"SeqScorer score:\s*([-\d.]+)", t)
        if m:
            rec["seqscorer"] = float(m.group(1))
        m = re.search(r"GC content:\s*([\d.]+)", t)
        if m:
            rec["gc"] = float(m.group(1))
    return rec


def discover(setting, chains, seed):
    """All present configs for (setting,chains,seed), as {steps: rec}."""
    out = {}
    for p in sorted(glob.glob(str(RUNS / f"is_{setting}_c{chains}_s*_seed{seed}_*"))):
        d = pathlib.Path(p)
        if not (d / "results.json").exists():
            continue
        r = read_run(d)
        out[r["steps"]] = r          # latest wins (sorted glob)
    return out


def fmt(x, n=2):
    return "—" if x is None else f"{x:.{n}f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chains", type=int, default=512)
    args = ap.parse_args()
    ch = args.chains

    timing = None
    tj = RUNS / "sampler_timing.json"
    if tj.exists():
        timing = {(c["setting"], c["steps_per_sample"]): c for c in json.loads(tj.read_text())["configs"]}

    seeds_seen = set()
    for s in (42, 1, 7):
        for setting in ("std", "hard"):
            if discover(setting, ch, s):
                seeds_seen.add(s)
    seeds = sorted(seeds_seen, key=lambda x: (x != 42, x))
    print(f"# Ising sweep-ablation summary — {ch} chains — seeds present: {seeds}\n")

    floors = {}
    for setting in ("std", "hard"):
        base_steps = BASE_STEPS[setting]
        print("=" * 92)
        print(f"## {setting.upper()}  (baseline steps={base_steps}, K={10*base_steps:.0e})   "
              f"rep2 x-check: mean {REP2[setting]['mean']}±{REP2[setting]['std']} / best {REP2[setting]['best']}")
        print("=" * 92)
        per_seed_pass = {}   # steps -> set(seeds where it passed)
        all_steps = set()
        for seed in seeds:
            data = discover(setting, ch, seed)
            if not data:
                continue
            base = data.get(base_steps)
            print(f"\n  seed {seed}:  baseline(steps={base_steps}) = "
                  + (f"mean {fmt(base['mean'])} ± {fmt(base['std'])}, best {fmt(base['best'])}" if base else "MISSING"))
            hdr = f"    {'steps':>6s} {'K':>7s} {'mean':>9s} {'Δmean':>8s} {'best':>9s} {'Δbest%':>8s} {'SeqSc':>9s} {'GC':>6s} {'parity':>8s}"
            print(hdr)
            for steps in sorted(data, reverse=True):
                r = data[steps]
                all_steps.add(steps)
                dmean = dbest = None
                verdict = "—"
                if base:
                    dmean = r["mean"] - base["mean"]
                    dbest = 100.0 * (r["best"] - base["best"]) / abs(base["best"])
                    mean_ok = abs(dmean) <= base["std"]
                    best_ok = abs(r["best"] - base["best"]) <= BEST_TOL * abs(base["best"])
                    if steps == base_steps:
                        verdict = "BASE"
                    else:
                        verdict = "PASS" if (mean_ok and best_ok) else f"FAIL{'' if mean_ok else 'μ'}{'' if best_ok else 'b'}"
                        if mean_ok and best_ok:
                            per_seed_pass.setdefault(steps, set()).add(seed)
                print(f"    {steps:>6d} {10*steps:>7.0e} {fmt(r['mean']):>9s} "
                      f"{('—' if dmean is None else f'{dmean:+.2f}'):>8s} {fmt(r['best']):>9s} "
                      f"{('—' if dbest is None else f'{dbest:+.3f}'):>8s} {fmt(r['seqscorer']):>9s} "
                      f"{fmt(r['gc'],3):>6s} {verdict:>8s}")

        # parity floor: smallest steps that passed on ALL present non-baseline seeds (42 required + held-out)
        required = set(seeds)
        cand_steps = sorted([s for s in per_seed_pass if per_seed_pass[s] >= required and s < base_steps])
        floor = cand_steps[0] if cand_steps else None
        floors[setting] = floor
        if floor:
            c = base_steps / floor
            print(f"\n  → PARITY FLOOR (passes on all seeds {sorted(required)}): steps={floor}  "
                  f"cut factor c = {base_steps}/{floor} = {c:.2f}×")
        else:
            passed_any = sorted(per_seed_pass)
            print(f"\n  → NO config passed on ALL required seeds {sorted(required)}. "
                  f"(passed on some seed: {passed_any or 'none'}) → bounded REFUTED on tested grid.")

        # energy axis at the floor (or note)
        if timing and floor:
            tb = timing.get((setting, base_steps)); tf = timing.get((setting, floor))
            if tb and tf:
                print(f"  → measured-GPU energy: baseline {tb['energy_J_140w']:.2f} J "
                      f"(wall {tb['timed_s']*1e3:.0f} ms) → floor {tf['energy_J_140w']:.2f} J "
                      f"(wall {tf['timed_s']*1e3:.0f} ms); measured cut {tb['timed_s']/tf['timed_s']:.2f}× "
                      f"(vs ideal {base_steps/floor:.2f}×)")
        print()

    print("=" * 92)
    print("VERDICT INPUTS")
    print("=" * 92)
    for setting in ("std", "hard"):
        f = floors[setting]
        if f:
            c = BASE_STEPS[setting] / f
            tier = "STRONG" if (setting == "std" and c >= 2 and f <= 1000) else ("≥2× cut" if c >= 2 else "WEAK")
            print(f"  {setting}: floor steps={f}, c={c:.2f}× → {tier} pass candidate "
                  f"(chip {81.8 if setting=='std' else 163.6:.1f}/{c:.2f} nJ)")
        else:
            print(f"  {setting}: no passing config on tested grid → bounded NEGATIVE (report, don't bury)")
    print("\n(P2.1 = mean within baseline σ AND best within ±0.5%, matched-seed, all seeds; "
          "strong pass = std c≥2× i.e. floor≤1000 on 42 AND {1,7}.)")


if __name__ == "__main__":
    main()
