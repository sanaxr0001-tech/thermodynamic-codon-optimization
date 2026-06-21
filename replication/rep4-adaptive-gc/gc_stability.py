#!/usr/bin/env python3
"""rep4 — reproduce the adaptive-GC stability result (Supp Note 4 / Fig S1).

Faithful to the paper's OWN closed-loop analysis (Eqs S35–S39): the host controller is closed by the
sampler's *equilibrium* GC response. We compute that equilibrium response EXACTLY from the real codon
biases (ecoli rarity + GC counts of the actual spike, independent-position softmax — the same
exponential-family model the paper linearises into χ). We then iterate the DIRECT rule λ=λ_true(ρ_t) vs
the ADAPTIVE clamped-integral rule, and sweep w_GC to locate the k≈1 threshold.

NO Gibbs sampling needed: the analysis is about the host loop with the sampler at equilibrium, which is
exactly the regime the paper studies ("given enough Gibbs sweeps ... the new bias drives the chain to a
new equilibrium"). Uses numpy only for the math.
"""
import json
import pathlib
import sys

import numpy as np

UP = pathlib.Path(__file__).resolve().parents[2] / "upstream"
sys.path.insert(0, str(UP))
from problem import SPIKE_PROTEIN_SEQ, SORTED_CODON_TABLE, get_ecoli_codon_rarity_scores, gc_count  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
RUNS = HERE / "runs"
RUNS.mkdir(exist_ok=True)

seq = SPIKE_PROTEIN_SEQ.replace(" ", "").upper()
rar = get_ecoli_codon_rarity_scores()
G = [np.array([gc_count(c) for c in SORTED_CODON_TABLE[a]], float) for a in seq]
R = [np.array([rar[c] for c in SORTED_CODON_TABLE[a]], float) for a in seq]
L = len(seq)
N3 = 3 * L
W_USAGE = 0.1
RHO_T = 0.5


def rho(lam, beta):
    """Equilibrium GC fraction under the per-position Gibbs softmax ∝ exp(β(−w_f·rarity + λ·g))."""
    tot = 0.0
    for g, r in zip(G, R):
        w = beta * (-W_USAGE * r + lam * g)
        w = w - w.max()
        p = np.exp(w)
        p /= p.sum()
        tot += float((g * p).sum())
    return tot / N3


def lam_true(rho_val, w_gc):
    return -2.0 * w_gc * (rho_val - RHO_T) / N3


def run_controller(rule, w_gc, betas, eta):
    lam = 0.0
    rhos, lams = [], []
    for beta in betas:
        r = rho(lam, beta)
        rhos.append(r)
        lams.append(lam)
        lt = lam_true(r, w_gc)
        if rule == "direct":
            lam = lt
        else:  # adaptive clamped-integral
            unc = lam - eta * (r - RHO_T)
            lo, hi = min(lam, lt), max(lam, lt)
            lam = min(max(unc, lo), hi)
    return np.array(rhos), np.array(lams)


T = 25
betas = np.logspace(np.log10(0.3), np.log10(100.0), T)
W_GC_MAIN = 1e5  # Fig S1 stress setting

rho_d, lam_d = run_controller("direct", W_GC_MAIN, betas, eta=1.0)
rho_a, lam_a = run_controller("adaptive", W_GC_MAIN, betas, eta=1.0)


def amp(x):
    return float(np.std(x[len(x) * 2 // 3:]))


def flip_rate(rhos):
    s = np.sign(rhos - RHO_T)
    return float(np.mean(s[1:] != s[:-1]))


# w_GC sweep for the direct rule (threshold near k = 2*w_gc/(3L) = 1)
w_grid = np.logspace(2, 5, 13)
sweep = []
for wg in w_grid:
    rd, ld = run_controller("direct", wg, betas, eta=1.0)
    k = 2 * wg / N3
    sweep.append({
        "w_gc": float(wg), "k": float(k), "amp_rho": amp(rd),
        "final_gc_energy": float(wg * (rd[-1] - RHO_T) ** 2),
    })

result = {
    "config": {"seq_len": L, "N3": N3, "T": T, "w_gc_main": W_GC_MAIN, "rho_T": RHO_T,
               "beta_min": 0.3, "beta_max": 100.0, "eta": 1.0},
    "direct": {"rho": rho_d.tolist(), "lam": lam_d.tolist(),
               "amp_rho_last3rd": amp(rho_d), "flip_rate": flip_rate(rho_d),
               "rho_range_last3rd": [float(rho_d[T*2//3:].min()), float(rho_d[T*2//3:].max())],
               "lam_range_last3rd": [float(lam_d[T*2//3:].min()), float(lam_d[T*2//3:].max())],
               "mean_abs_dev": float(np.mean(np.abs(rho_d[T*2//3:] - RHO_T)))},
    "adaptive": {"rho": rho_a.tolist(), "lam": lam_a.tolist(),
                 "amp_rho_last3rd": amp(rho_a),
                 "final_rho": float(rho_a[-1]), "final_lam": float(lam_a[-1]),
                 "mean_abs_dev": float(np.mean(np.abs(rho_a[T*2//3:] - RHO_T)))},
    "sweep": sweep,
    "k_threshold_predicted": 1.0,
    "w_gc_at_k1": float(N3 / 2),
}
(RUNS / "gc_stability.json").write_text(json.dumps(result, indent=2))

print("=" * 64)
print(f"DIRECT rule  (w_GC={W_GC_MAIN:.0e}):  flip_rate={result['direct']['flip_rate']:.2f}  "
      f"amp={result['direct']['amp_rho_last3rd']:.3f}  "
      f"rho∈{[round(x,3) for x in result['direct']['rho_range_last3rd']]}  "
      f"lam∈{[round(x,2) for x in result['direct']['lam_range_last3rd']]}  "
      f"|rho-0.5|={result['direct']['mean_abs_dev']:.3f}")
print(f"ADAPTIVE rule (w_GC={W_GC_MAIN:.0e}): final_rho={result['adaptive']['final_rho']:.3f}  "
      f"final_lam={result['adaptive']['final_lam']:.3f}  "
      f"|rho-0.5|={result['adaptive']['mean_abs_dev']:.4f}")
print("PAPER: direct → period-2 ρ∈{0.27,0.64}, λ∈{+11.9,−7.3}, flip=1.00, |ρ-0.5|≈0.19;")
print("       adaptive → ρ≈0.5, λ≈−0.05, |ρ-0.5|≈0.005")
print("threshold sweep (k = 2·w_GC/3L):")
for s in sweep:
    print(f"  w_GC={s['w_gc']:.1e}  k={s['k']:.2f}  amp(ρ)={s['amp_rho']:.3f}")
print(f"predicted threshold k≈1 at w_GC≈{result['w_gc_at_k1']:.0f}")

# ---- Fig-S1-style 4-panel plot ----
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 2, figsize=(11, 8))
    ax[0, 0].plot(rho_d, "r.-", label="direct λ=λ_true")
    ax[0, 0].plot(rho_a, "b.-", label="adaptive")
    ax[0, 0].axhline(RHO_T, ls=":", c="k"); ax[0, 0].set_title("(a) GC fraction ρ"); ax[0, 0].legend(); ax[0, 0].set_xlabel("annealing step")
    ax[0, 1].plot(lam_d, "r.-"); ax[0, 1].plot(lam_a, "b.-"); ax[0, 1].set_title("(b) linear GC coefficient λ"); ax[0, 1].set_xlabel("annealing step")
    ks = [s["k"] for s in sweep]; amps = [s["amp_rho"] for s in sweep]
    ax[1, 0].loglog(ks, np.maximum(amps, 1e-4), "ks-"); ax[1, 0].axvline(1.0, ls="--", c="gray")
    ax[1, 0].set_title("(c) oscillation amplitude vs k=2w_GC/3L"); ax[1, 0].set_xlabel("k"); ax[1, 0].set_ylabel("std(ρ) last third")
    wgs = [s["w_gc"] for s in sweep]; fe = [max(s["final_gc_energy"], 1e-2) for s in sweep]
    ax[1, 1].loglog(wgs, fe, "ks-"); ax[1, 1].set_title("(d) final GC-term energy"); ax[1, 1].set_xlabel("w_GC")
    fig.tight_layout(); fig.savefig(RUNS / "gc_stability.png", dpi=140)
    print(f"saved {RUNS/'gc_stability.png'}")
except Exception as e:
    print("plot skipped:", e)
