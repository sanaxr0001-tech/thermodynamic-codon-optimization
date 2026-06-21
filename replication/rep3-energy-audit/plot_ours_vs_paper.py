#!/usr/bin/env python3
"""rep3 — 'ours vs paper' energy comparison (reproduces Figure 2 / Table 3 with our RTX-4060 numbers).

Groups:
  - Thermo chip (MODEL — no chip ran it): same numbers for paper & ours (a calculation).
  - GPU idealised (FLOPs/peak × TDP): reproduced EXACTLY (arithmetic).
  - GPU measured (wall × TDP): paper = RTX 3090 / 4080-laptop; ours = RTX 4060 Laptop (×140 W).
"""
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

HERE = pathlib.Path(__file__).resolve().parent
RUNS = HERE / "runs"; RUNS.mkdir(exist_ok=True)

# (label, energy_J, group_key)
CHIP = "Thermo chip  (MODEL — never run on a chip)"
IDEAL = "GPU idealised  (FLOPs×peak)  — reproduced exactly"
MPAP = "GPU measured  — paper (RTX 3090 / 4080-lap)"
MOUR = "GPU measured  — OURS (RTX 4060 Laptop, ×140 W)"

rows = [
    ("Potts, chip",        0.84e-9, CHIP),
    ("Ising, chip",        82e-9,   CHIP),
    ("Potts, GPU",         13e-6,   IDEAL),
    ("Ising, GPU",         20e-3,   IDEAL),
    ("GA, GPU",            59e-3,   IDEAL),
    ("Potts, GPU",         245e-3,  MPAP),
    ("Ising, GPU",         84.0,    MPAP),
    ("GA, GPU",            21.0,    MPAP),
    ("Potts, GPU",         1.14,    MOUR),
    ("Ising, GPU",         648.0,   MOUR),
    ("GA, GPU",            3388.0,  MOUR),
]

style = {  # color, hatch
    CHIP:  ("#1f4e79", ""),
    IDEAL: ("#5b9bd5", ""),
    MPAP:  ("#7f7f7f", "//"),
    MOUR:  ("#e07b39", "//"),
}


def fmt(x):
    if x >= 1:    return f"{x:.3g} J"
    if x >= 1e-3: return f"{x/1e-3:.3g} mJ"
    if x >= 1e-6: return f"{x/1e-6:.3g} µJ"
    return f"{x/1e-9:.2g} nJ"   # 82e-9 -> 82 nJ ; 0.84e-9 -> 0.84 nJ


# layout: group blocks top→bottom with gaps
groups = [CHIP, IDEAL, MPAP, MOUR]
y, labels, ypos = 0.0, [], []
bars = []
for g in groups:
    for (lab, val, gk) in rows:
        if gk != g:
            continue
        ypos.append(y); labels.append(lab); bars.append((val, gk)); y += 1.0
    y += 0.8  # gap between groups

fig, ax = plt.subplots(figsize=(10, 7))
ypos_top = [max(ypos) - p for p in ypos]  # invert so first is at top
for yp, lab, (val, gk) in zip(ypos_top, labels, bars):
    c, h = style[gk]
    ax.barh(yp, val, height=0.8, color=c, hatch=h, edgecolor="black", linewidth=0.6)
    ax.text(val * 1.4, yp, fmt(val), va="center", ha="left", fontsize=8.5)

ax.set_yticks(ypos_top)
ax.set_yticklabels(labels, fontsize=9)
ax.set_xscale("log")
ax.set_xlim(1e-10, 5e5)
ax.set_xlabel("Energy (J)  [log scale]")
ax.set_title("Energy to optimize spike-protein codons — our reproduction vs paper")
ax.axvline(82e-9, ls=":", c="gray", lw=1)
ax.text(82e-9, max(ypos_top) + 0.7, "Ising chip = 82 nJ (ref)", fontsize=7.5, ha="center", color="gray")

legend = [Patch(facecolor=style[g][0], hatch=style[g][1], edgecolor="black", label=g) for g in groups]
ax.legend(handles=legend, loc="upper right", fontsize=8, framealpha=0.95)
ax.grid(axis="x", which="both", alpha=0.25)
fig.tight_layout()
out = RUNS / "ours_vs_paper_energy.png"
fig.savefig(out, dpi=160)
print(f"saved {out}")

# also print the comparison table
print("\nTSU(82 nJ) advantage vs the MEASURED GPU number:")
for lab, val in [("Ising paper(84 J)", 84.0), ("Ising OURS(648 J)", 648.0)]:
    print(f"  {lab:18s}: {val/82e-9:.1e}x")
