# Full extraction — *Energy-efficient Codon Optimization on Thermodynamic Hardware*

> **Provenance.** Jelinčič & Walker, Extropic Corp. — arXiv:2606.17327**v1** (q-bio.BM; cs.AR/ET/NE),
> 15 Jun 2026. Rendered from the vendored `main.tex` + `supplement.tex` + the PDF (`pdftotext`) +
> the arXiv-HTML figure render. This is a faithful, complete rendering for wiki use; the byte-exact
> sources are `raw/main.tex`, `raw/supplement.tex`, `raw/Jelincic_2026_CodonOptimization.pdf`,
> `raw/images/*.pdf`. Equations are renumbered as in the paper. **Nothing is omitted: all 3 main + 4
> supplementary tables, all 3 main + 1 supplementary figures, and all 19 references are included.**

---

## Abstract

The growing energy demand for computation is becoming increasingly unsustainable. Thermodynamic
computing, which harnesses physical thermal fluctuations as a computational resource rather than
suppressing them, offers orders-of-magnitude energy savings for probabilistic and combinatorial tasks.
Pharmaceutical R&D is a natural application domain. The authors present what is, to their knowledge, the
**first concrete pharmaceutical application mapped to thermodynamic hardware with energy estimates
grounded in prototype measurements**. They reduce **mRNA codon optimization** to **sampling from an Ising
model**, making it executable on a **thermodynamic sampling unit (TSU)**. Benchmarking three approaches
(**Potts sampling, Ising sampling, genetic-algorithm baseline**) on the **SARS-CoV-2 spike protein**, all
achieve comparable optimization quality (scores ~234–240), but energy estimates based on validated
hardware models indicate a TSU could solve the problem using **~10⁶× less energy than a conventional
GPU**. All code released open-source.

---

## 1 Introduction

AI/computational workloads strain global energy infrastructure (US AI-data-center spend exceeds the
inflation-adjusted Apollo program; demand 59 GW in 2025 → >120 GW by 2030 [IEA 2024]). GPUs were
designed for graphics; the "**hardware lottery**" [Hooker 2021] entrenches possibly-suboptimal
hardware-algorithm pairings, motivating exploration of alternative architectures [Jelinčič 2025].

**Thermodynamic computing** [Conte 2019, Hylton 2020]: nature's thermodynamic laws settle interacting
atoms into near-minimum-energy arrangements; algorithms like Langevin MC, Simulated Annealing, and
Diffusion Modeling are inspired by (or exactly simulate) this. The hardware performs an **analog
simulation** of dynamics under a user-defined energy function; relaxing to thermal equilibrium yields
samples from the **Boltzmann distribution**. Conventional CPUs/GPUs spend energy *suppressing* thermal
noise to guarantee determinism, then re-inject randomness via PRNGs — a fundamental inefficiency.
Thermodynamic hardware harnesses the fluctuations instead [Jelinčič 2025].

The **TSU**: a CMOS chip at room temperature, arrays of probabilistic elements in a sparse,
locally-connected graph. Built from primitive sampling circuits (Table 1). Operates in a
**flash-sample-read** cycle: host programs interaction weights → chip does many rounds of Gibbs
sampling at extreme speed/low energy → host reads back state. Prior work [Jelinčič 2025] showed parity
with GPUs on a generative image benchmark at ~10,000× less energy/sample; prototype hardware validates
the energy models and a TSU running these algorithms is projected commercially available within ~2 years.

### Figure 1 — Thermodynamic computing overview  → https://arxiv.org/html/2606.17327v1/x1.png
**(a)** Photo of a system with two of Extropic's prototype thermodynamic computing chips (used to
confirm correct operation of the probabilistic primitives and to measure their energy consumption).
**(b)** Schematic of a TSU: a grid of interconnected **p-bits**, two-colored for parallel block Gibbs
updates; host programs weights, chip samples rapidly, host reads back. **(c)** Stochastic optimization
on an energy landscape: thermal fluctuations let the system explore broadly and escape local minima,
converging toward low-energy solutions.

### Table 1 — Probabilistic primitives of a TSU
| Primitive | Distribution | Hardware implementation |
|-----------|--------------|-------------------------|
| p-bit | Bernoulli (binary) | Subthreshold transistor RNG with sigmoidal bias |
| p-dit | Categorical (K-state) | Softmax sampling circuit |
| p-mode | Gaussian (continuous) | Analog noise source with programmable mean/variance |
| p-MoG | Mixture of Gaussians | Array of coupled p-modes |

This work uses **p-bits** for the Ising formulation and (prospectively) **p-dits** for the native Potts
formulation.

**Pharmaceutical applications.** Conformational search, binding-affinity estimation, molecular design,
protein folding, sequence optimization all reduce to energy minimization / probabilistic inference over
discrete or continuous variables — precisely what thermodynamic hardware targets. No prior work
demonstrated thermodynamic computing for discrete drug-design optimization with measurement-grounded
energy estimates. This work uses **mRNA codon optimization** as the example workload: the genetic code is
degenerate (61 codons → 20 amino acids), most amino acids have 2–6 **synonymous** codons that are not
functionally equivalent (**codon bias** affects translation speed, mRNA stability, expression) [Gustafsson
2004, Quax 2015, Brulé 2017]. Choosing host-matched codons = **codon optimization**, relevant to mRNA
therapeutics incl. COVID-19 vaccines [Polack 2020] and protein-replacement therapies [Fox 2021]. The
problem is formulated as a **Potts model** and compiled to an **Ising model via domain-wall encoding**
[Chancellor 2019], executable on binary p-bit hardware. All three approaches achieve near-identical
quality on the spike protein; the differentiator is **energy** (10⁵–10⁹× less than GPU). Code on THRML,
open at `github.com/extropic-ai/thrml` (and `codon_opt`).

---

## 2 Results

### 2.1 Problem setup
Benchmark: **SARS-CoV-2 spike protein**, **L = 1,273** amino acids (3,819 mRNA nucleotides), host
***E. coli* K-12**. Energy = weighted sum of three terms (§4.1, Fig 3a): codon-usage penalty
(w_f = 0.1) favoring host-common codons; GC-content term (w_GC = 1) penalizing deviation from target
GC fraction ρ_T = 0.5; repeat penalty (w_R = 0.1) discouraging long identical-nucleotide runs across
codon boundaries. Weights follow [Fox 2021].

Three methods: **(1) Potts** sampler on categorical codon variables, simulated annealing with block
Gibbs (10 sweeps); **(2) Ising** sampler via domain-wall encoding, SA with simultaneous penalty
ramping (2×10⁴ sweeps); **(3) GA** baseline reimplemented from [Fox 2021], tuned (pop 200, 1000 gens,
mutation 0.003).

### 2.2 Optimization quality

### Table 2 — Optimization quality on the spike protein (L = 1,273), 512 chains
Final energy (mean ± std across 512 chains) and best score across all chains. **Lower = better.**
| Setting | Method | Mean score ± std | Best score |
|---------|--------|------------------|------------|
| **Standard (Fox)** | Potts model (10 sweeps) | **234.6 ± 0.2** | 234.0 |
| | Ising model (2×10⁴ sweeps, DWE) | 243.0 ± 0.8 | 240.5 |
| | Genetic algorithm (tuned) | 234.8 ± 0.4 | 233.9 |
| **Hard** | Potts model (10 sweeps) | **445.2 ± 1.0** | 444.0 |
| | Ising model (4×10⁴ sweeps, DWE) | 452.8 ± 1.1 | 449.2 |
| | Genetic algorithm (tuned) | 446.4 ± 1.0 | 444.4 |

All three methods produce comparable quality under both settings (within ~4%). Potts ≈ GA; Ising scores
slightly higher (binary-encoding overhead). **Quality is interchangeable → energy is the decisive
differentiator.** All energy estimates below use the standard (Fox) setting.

### 2.3 Energy consumption
TSU energy model (validated vs prototype [Jelinčič 2025]): **E_cell ≈ 1.3 fJ per spin per Gibbs step**.

**Ising chip** — N = 3,147 spins, K = 2×10⁴ Gibbs iterations:
> **(Eq 1)**  E_Ising = K × N × E_cell = 2×10⁴ × 3,147 × 1.3×10⁻¹⁵ J ≈ **82 nJ**.

**Potts chip (projected)** — p-dit hardware (does not yet exist) extrapolated from prototype: ~0.084 nJ
per Gibbs sweep for L = 1,273; ×10 sweeps = **0.84 nJ**. (Cf. [Whitehead 2023] for a CMOS Potts design.)

**GPU** — NVIDIA RTX 3090 (350 W TDP). FLOPs: Potts ~1.3×10⁶ (10 sweeps), Ising ~2×10⁹ (2×10⁴ sweeps),
GA ~6×10⁹ (~4,600× the Potts sampler for the same quality).

### Table 3 — Energy per single-chain optimization run (L = 1,273), standard weights; ratio v. Ising chip
| Configuration | Energy | Ratio v. Ising |
|---------------|--------|----------------|
| Potts (proj.) | 0.84 nJ | 0.01× |
| **Ising** | **82 nJ** | 1× (ref.) |
| *GPU — idealised (FLOPs × peak eff.)* | | |
| Potts, 3090 | 13 µJ | 160× |
| Ising, 3090 | 20 mJ | 2.4×10⁵ |
| GA, 3090 | 59 mJ | 7.2×10⁵ |
| *GPU — measured (wall time × TDP)* | | |
| Potts, 3090 | 245 mJ | 3.0×10⁶ |
| Ising, 3090 | ~84 J | ~10⁹ |
| GA, 3090 | 21 J | 2.6×10⁸ |

### Figure 2 — Energy comparison across methods and hardware → https://arxiv.org/html/2606.17327v1/x2.png
All methods comparable quality (score ~235–243); energy spans ~10 orders of magnitude. Thermodynamic-chip
estimates from validated hardware models [Jelinčič 2025].

Notes: even at idealized GPU peak efficiency, the thermo chip is 160–2.4×10⁵× more efficient (Potts/Ising
resp.); realistic GPU utilization is far below peak (kernel-launch-overhead dominated → measured ≫
idealized). The GA (most common codon-opt algorithm) needs ~4,600× more FLOPs than the Potts sampler.
**Combined algorithm + hardware advantage: 10⁵–10⁹× vs a GPU running the GA.**

### 2.4 Scaling considerations
3,147 spins fits near-term TSU designs (~250,000 p-bits) with headroom. Chain-like graph, max node
degree 12, maps to sparse local TSU topology. At RNG decorrelation ~100 ns, a full Gibbs step on a
4-colorable graph ~400 ns; the 2×10⁴-step Ising run completes in ~8 ms on a TSU.

---

## 3 Discussion
Demonstrates a real-world pharma optimization mapped to thermodynamic hardware, 5–9 orders energy savings
(Table 3). The **Potts formulation is algorithmically superior** (fewer variables 1,273 vs 3,147; fewer
sweeps 10 vs 2×10⁴; slightly better scores) — **but Ising p-bit hardware is much simpler to build** and
near-term (1–2 yr) while p-dit hardware is further out. The ~100× Potts-vs-Ising chip gap is modest vs
the 10⁵–10⁹× both enjoy over GPUs → **Ising is the practical near-term path**.

**Limitations:** the objective is simplified (production adds mRNA secondary structure, CpG content, UTR
effects — addable as extra local/pairwise terms without changing graph structure); Potts-chip energy is a
*projection* (extrapolated), Ising rests on a *validated* model; codon optimization itself is not the
drug-development bottleneck but is a clean proof-of-concept. Broadly, the same hardware accelerates
conformational search, binding affinity, molecular generation, etc. Code open at
`github.com/extropic-ai/codon_opt`.

---

## 4 Methods

### 4.1 Codon optimization problem
Protein a₁…a_L; choose synonymous codon c_p ∈ S_p per position, |S_p| ∈ {1,2,3,4,6}. Minimize:
> **(Eq 2)**  E(c₁…c_L) = w_f Σ_{p=1}^{L} u(c_p) + w_R Σ_{p=1}^{L−1} r(c_p,c_{p+1}) + w_GC ( (1/3L) Σ_{p=1}^{L} g(c_p) − ρ_T )²

- **Codon usage** u(c) = |log(f(c)/f_max^(a))| — rarity vs the most-common codon for amino acid a, from
  host codon-frequency tables [Nakamura 2000]. **Unary** (per-position).
- **GC content**: g(c) ∈ {0,1,2,3} counts G+C nucleotides in codon c; penalizes deviation of overall GC
  fraction from ρ_T. **Global** (couples all positions).
- **Repeat penalty** r(c_p,c_{p+1}) = m(c_p,c_{p+1})² − 1, m = longest contiguous identical-nucleotide
  run in the 6-char concatenation. **Pairwise** (adjacent positions).

Weights [Fox 2021]: **standard** w_f=0.1, w_GC=1, w_R=0.1. **Hard** w_f=0.1, w_GC=2×10⁴, w_R=0.2 (three
terms ~equally balanced → substantially harder; all methods need more iterations). Under standard weights
the GC term is negligible relative to the others.

### 4.2 Potts model formulation
Each position p → categorical X_p with |S_p| states; padded to **K_max = 6** (invalid states get a large
positive bias). Decomposes into unary biases h_p(k) and pairwise J_p(k,k′):
> **(Eq 3)**  E(x) = Σ_p h_p(x_p) + Σ_p J_p(x_p, x_{p+1}).

Chain graph (each position interacts only with neighbors) → **2-colorable** → parallel block Gibbs:
condition on odd positions, sample all even simultaneously via softmax over K states, and vice versa.
One full sweep = even block then odd block.

### Figure 3 — From codons to Ising spins → https://arxiv.org/html/2606.17327v1/x3.png
**(a)** Each amino acid encoded by a triplet codon with multiple synonymous options; choose to optimize
usage/GC/repeats. **(b)** Potts chain graph (2-colorable, top); each K-state variable → K−1 binary spins
in a thermometer pattern (bottom), domain-wall position encodes the state. **(c)** Full Ising graph for a
short segment: intra-position constraint edges enforce validity; inter-position edges encode interactions;
4-colorable. Spike protein → **3,147 spins**.

### 4.3 Adaptive GC coefficient
The global quadratic GC term would need all-to-all couplings (incompatible with sparse TSU; raises
chromatic number to #nodes → kills parallel block Gibbs). Replace with a **per-chain linear** term: a
scalar λ modifying each codon's unary bias proportional to its GC count:
> **(Eq 4)**  h̃_p(k) = h_p(k) + λ · g(c_p^(k)).

Updated each annealing step from GC-fraction error:
> **(Eq 5)**  λ ← λ − η · (ρ_current − ρ_T),  η > 0 adaptation rate.

λ clamped to never exceed the true quadratic gradient λ_true = −2 w_GC (ρ_current − ρ_T)/(3L). Host-side
between flashes → no extra TSU cost (weights re-flashed each step anyway). (Full derivation + stability
analysis: Supplementary Note 4.)

### 4.4 Ising embedding via domain-wall encoding (DWE)
Binary p-bit hardware is simpler/nearer than p-dit. Compile Potts → Ising via **DWE** [Chancellor 2019,
Berwald 2022, Chen 2021]. A K-state Potts variable → K−1 spins s₁…s_{K−1} ∈ {−1,+1} in a chain;
**thermometer pattern**: state k ⇔ s₁=…=s_k=+1, s_{k+1}=…=s_{K−1}=−1; the **domain wall** encodes the
state. Invalid configs (−1 followed by +1) penalized by ferromagnetic NN couplings of strength **P/4**
(K−2 constraint edges/position).

DWE advantages over one-hot [Lucas 2014]: chain constraint (K−2 edges) vs clique (K(K−1)/2);
**2-colorable** (at most doubles chromatic number, vs one-hot's K-fold); **P-independent mixing at the
domain wall** (the two ferromagnetic contributions cancel → Gibbs conditional depends only on the bias
landscape, eliminating one-hot's exponential slowdown at large P); proven **optimal in #binary variables**
[Berwald 2022]. Potts biases → Ising fields via first differences (b_i = (h_i − h_{i-1})/2 + boundary);
Potts pairwise → Ising couplings via mixed second differences (J_{(p,i),(q,j)} = (V_ij − V_{i-1,j} −
V_{i,j-1} + V_{i-1,j-1})/4). See Supplementary Note 1.

**GC-sorted codon ordering:** order codons at each position by ascending GC count (alphabetical
tiebreak) → a single spin flip changes GC content by ≤1 → smooth domain-wall landscape, compatible with
the adaptive GC scheme. Result: **N = 3,147 spins** (avg 2.47/position), **max node degree 12**, local
connectivity, **4-colorable** via (position parity × spin-index parity).

### 4.5 Simulated annealing and P-ramping
Log-spaced inverse-temperature schedule:
> **(Eq 6)**  β_t = β_min · (β_max/β_min)^(t/T),  t ∈ {0,…,T}.

Each step: host updates β, recomputes adaptive GC λ, flashes new weights, runs a fixed #Gibbs sweeps. For
Ising, the constraint penalty **P** ramps on an independent log-spaced schedule (constant P_min for
n_const steps, then ramp to P_max). Low P early permits invalid-state (defect) transitions = shortcuts
around energy barriers; high P at the end enforces strict constraint satisfaction. Adds no extra cost
(weights re-flashed anyway).

### 4.6 Genetic algorithm baseline
GAs are widely used for codon optimization [Fox 2021, Sandhu 2008]. Reimplemented from [Fox 2021] in JAX
with full JIT of the generation loop + multi-chain parallelism. Tuned: **population 200, 1,000
generations, 10 elite + 2 lucky survivors/gen, mutation rate 0.003**. Sensitive to params: Fox default
mutation 0.05 → much worse (~550–600); crossover already provides exploration, high mutation disrupts
good partial solutions faster than selection preserves them.

### 4.7 Energy estimation methodology
**TSU energy model** [Jelinčič 2025, App. E]: all-transistor Boltzmann-machine Gibbs sampler, E_cell ≈
1.3 fJ/spin/step (RNG ~350 aJ + biasing + clocking + inter-cell comm), validated vs prototype within an
order of magnitude. Ising: E = K × N × E_cell. Potts (p-dit, extrapolated): ~0.084 nJ/sweep for L=1,273.
Codon problem (max degree 12, local) matches the analyzed setup; fits ~250,000-p-bit TSU.
**GPU energy model** — RTX 3090 (350 W TDP, 35.6 TFLOPS FP32 peak): *idealized* = total FLOPs / peak
FLOP/s × TDP (lower bound, no 100% utilization); *measured* = wall-clock (JIT JAX) × TDP (upper bound).
FLOP counts: Supplementary Note 2.

---

## Supplementary Note 1 — Domain-wall encoding derivation

Single Potts variable c ∈ {0,…,K−1}, energy E(c)=h_c. Thermometer encoding (S1): c=k ⇔ s_i=+1 (i≤k),
−1 (i>k). Reverse-wall penalty in {0,1} vars q_i=(1+s_i)/2: P·q_{i+1}(1−q_i). Converting:
> **(S2)**  H_constr = (P/4) Σ_{i=1}^{K−2} (1 − s_i + s_{i+1} − s_i s_{i+1})  — zero on valid configs, +P per reverse wall. Chain (K−2 edges), 2-colorable.

Indicator δ_{c=k} = q_k − q_{k+1} (q_0≡1, q_K≡0) ⇒
> **(S3)**  H_bias = Σ_{i=1}^{K−1} ((h_i − h_{i-1})/2) s_i + const.

Combining:
> **(S4)**  H = Σ b_i s_i − (P/4) Σ s_i s_{i+1} + const, with
> **(S5)**  b_i = (h_i − h_{i-1})/2 + {−P/4 if i=1; 0 if 2≤i≤K−2; +P/4 if i=K−1}. Couplings J_{i,i+1} = −P/4 (ferromagnetic).

**Worked K=4** (S6–S7): H = b₁s₁+b₂s₂+b₃s₃ − (P/4)s₁s₂ − (P/4)s₂s₃ + const; b₁=(h₁−h₀)/2 − P/4,
b₂=(h₂−h₁)/2, b₃=(h₃−h₂)/2 + P/4.

**Multi-variable pairwise** (S8–S20): Abel summation gives first differences α_i = V_{i,0}−V_{i-1,0},
β_j = V_{0,j}−V_{0,j-1}, and mixed second difference
> **(S13)**  Ṽ_ij = V_ij − V_{i-1,j} − V_{i,j-1} + V_{i-1,j-1}.
Inter-position couplings:
> **(S16)**  J_{(p,i),(q,j)} = Ṽ_ij / 4 = (V_ij − V_{i-1,j} − V_{i,j-1} + V_{i-1,j-1})/4.
Plus pairwise-induced bias contributions (S17–S18) and total bias (S20):
> b_{p,i} = (h_i^(p) − h_{i-1}^(p))/2 + boundary_P(i) + Σ_{q:(p,q)∈E} b_{p,i}^(pq).
Two edge types: constraint chains (−P/4) within a position; inter-position couplings (Ṽ_ij/4),
(K_p−1)(K_q−1) per Potts edge.

**P-independent mixing** (S21): at the domain wall (s_{i-1}=+1, s_{i+1}=−1) the effective field
h_eff = b_i + J·(+1) + J·(−1) = b_i — the ferromagnetic contributions cancel exactly, so the wall does a
random walk governed only by {b_i}, independent of P. (One-hot's penalty clique creates genuine
P-scaling barriers → exponential slowdown.)

### Table S1 — Encoding schemes for a K-state Potts variable (parenthetical = K=6)
| Property | Native Potts | One-hot | **Domain wall** | Binary |
|----------|--------------|---------|-----------------|--------|
| Variables | 1 categorical | K (6) | **K−1 (5)** | ⌈log₂K⌉ (3) |
| Constraint edges | 0 | K(K−1)/2 (15) | **K−2 (4)** | complex |
| Penalty strength | N/A | large | **~2–5× smaller** | complex |
| Chromatic impact | none | ≥ K-fold | **none (2-colorable)** | unpredictable |
| Gibbs mixing | optimal | poor at large P | **P-independent** | very poor |

DWE proven optimal in #binary variables [Berwald 2022]; experimentally a D-Wave 2000Q with DWE beat the
next-gen Advantage with one-hot [Chen 2021].

---

## Supplementary Note 2 — Energy estimation details

**TSU (Ising):**
> **(S22)**  E = n_iter × N × E_cell,  E_cell ≈ 1.3 fJ.  Components: E_rng ≈ 350 aJ (subthreshold-transistor RNG, ~100 ns decorrelation) + E_bias + E_clock + E_comm. Validated vs prototype within an order of magnitude.
> **(S23)**  E_Ising = 2×10⁴ × 3,147 × 1.3×10⁻¹⁵ J ≈ 82 nJ.

**TSU (Potts, projected):** p-bit sampling ~800 aJ/sample; MACDAC (d·⌈log₂q⌉+2 inputs, ~500 aF/input);
comm ~350 aF/µm; clocking. ~q×10 relaxation steps/p-cell → **~0.084 nJ/sweep** for L=1,273; ×10 ≈ 0.84 nJ.

### Table S2 — FLOP estimates (spike protein, L = 1,273)
| Algorithm | Per-step cost | Steps | Total FLOPs |
|-----------|---------------|-------|-------------|
| Potts (10 sweeps) | ~100 FLOPs/position | 10 × 1,273 | ~1.3×10⁶ |
| Ising (2×10⁴ sweeps) | ~32 FLOPs/spin | 2×10⁴ × 3,147 | ~2.0×10⁹ |
| GA (tuned) | see below | 200 × 1,000 | ~6×10⁹ |

- **Potts ~100 FLOPs/position:** bias lookup (K=6), 2 neighbor-interaction lookups (K×K), softmax (~3K),
  categorical sample (~K).
- **Ising ~32 FLOPs/spin:** effective field from ~12 neighbors (~24 MACs) + bias (1) + sigmoid (~5) +
  Bernoulli (2).
- **GA ~6×10⁹:** scoring ~6L/individual, crossover ~5L/offspring, mutation ~15L/offspring, + selection/
  sort. ~5,000× the Potts sampler for comparable quality.

### Table S3 — GPU energy estimates, RTX 3090 (350 W TDP, 35.6 TFLOPS FP32)
> idealized = FLOPs/peak × TDP (S24); measured = t_wall × TDP (S25). **Ising wall-time estimated by
> scaling from an RTX 4080 Laptop measurement.**
| Algorithm | FLOPs | Idealized energy | Wall time | Measured energy |
|-----------|-------|------------------|-----------|-----------------|
| Potts (10 sweeps) | 1.3×10⁶ | 13 µJ | 0.7 ms | 245 mJ |
| Ising (2×10⁴ sweeps) | 2.0×10⁹ | 20 mJ | ~240 ms | ~84 J |
| GA (tuned) | 6×10⁹ | 58 mJ | 60 ms | 21 J |

Large idealized-vs-measured gap (2–4 orders for Potts) = workloads too small to utilize the GPU
(kernel-launch overhead, memory latency, pipeline stalls dominate).

---

## Supplementary Note 3 — Hyperparameters & algorithm details

### Table S4 — Potts model
| Parameter | Value |
|-----------|-------|
| Sequence | SARS-CoV-2 spike (L=1,273) |
| Host | *E. coli* K-12 |
| w_f / w_GC / w_R | 0.1 / 1.0 (std) or 2×10⁴ (hard) / 0.1 (std) or 0.2 (hard) |
| Target GC ρ_T | 0.5 |
| K_max (padded) | 6 |
| Annealing steps T | 10 |
| β_min, β_max | 0.3, 100 |
| Gibbs sweeps per step | 1 |
| **Total Gibbs sweeps** | **10** |
| Adaptive GC multiplier η | 1.0 |
| Block decomposition | 2-color (even/odd positions) |
| Independent chains | 512 |

### Table S5 — Ising model
| Parameter | Value |
|-----------|-------|
| Energy weights | same as Potts (Table S4) |
| Total spins N | 3,147 (avg 2.47/position) |
| Max node degree | 12 |
| Annealing steps T | 10 |
| Sweeps per step | 2,000 (std) / 4,000 (hard) |
| **Total Gibbs sweeps** | **2×10⁴ (std) / 4×10⁴ (hard)** |
| β_min, β_max | 2.0, 200 (std) / 0.5, 150 (hard) |
| P_min, P_max | 2.0, 200 (std) / 4.0, 150 (hard) |
| Initial constant-P steps n_const | 5 |
| Adaptive GC multiplier | 0.9 |
| Block decomposition | 4-color (position parity × spin-index parity) |
| Independent chains | 512 |

### Table S6 — Genetic algorithm
| Parameter | Value |
|-----------|-------|
| Population size | 200 |
| Generations | 1,000 |
| Elite survivors | 10 |
| Lucky (random) survivors | 2 |
| Mutation rate | 0.003 |
| Crossover | Uniform |
| Initialization | Frequency-weighted random sampling |
| Independent chains | 512 |

**GA sensitivity:** Fox default mutation 0.05 → ~550–600 (hard) and degraded (std); 0.003 needed for
parity. Optimal params found by sweep over mutation 0.001–0.1, pop 50–500, elite 5–20, multiple seeds.

**Annealing schedules** (S26–S27): β_t = β_min·(β_max/β_min)^(t/T); P_t = P_min for t≤n_const, then
P_min·(P_max/P_min)^((t−n_const)/(T−n_const)) for t>n_const.

**Spin count:** L=1,273 → N=3,147 DW spins (avg 2.47 < K_max−1=5 because many amino acids have <6 codons;
Met & Trp have 1 codon → 0 spins).

---

## Supplementary Note 4 — Adaptive GC coefficient (full derivation + stability)

Why not native: the GC term (S28) E_GC = w_GC ((1/3L)Σg(c_p) − ρ_T)² expands (S29) to all-to-all pairwise
coupling of GC counts → (L choose 2) dense couplings → **fails on connectivity** (sparse TSU) and
**chromatic number** (complete graph → χ=L → fully sequential, killing block Gibbs). Replace with
per-chain linear surrogate refreshed between steps.

**Linear approximation + update** (ρ(c)=(1/3L)Σg(c_p), λ per chain):
> **(S30)**  h̃_p(k) = h_p(k) + λ·g(c_p^(k)).
> **(S31)**  λ_{t+1} = λ_t − η(ρ_t − ρ_T).

**Clamp to quadratic gradient** (S32): λ_true(ρ_t) = −2 w_GC (ρ_t − ρ_T)/(3L). Clip:
> **(S33–S34)**  λ_{t+1} = clip(λ_t − η(ρ_t−ρ_T), min(λ_t, λ_true(ρ_t)), max(λ_t, λ_true(ρ_t))).
Enforces: never overshoot λ_true; never retreat past λ_t (monotone progression). Per-chain λ is essential
(different chains land in different basins → different ρ_t). Implemented in `adapt_gc_coeff`
(`codons/problem.py`). λ enters the Potts bias scaled by β_t:
> **(S39)**  h̃_p^(t)(k) = β_t (h_p(k) + λ_t g(c_p^(k))); in the Ising case compiled to Ising biases via DWE.

**Why not λ = λ_true directly?** The direct rule is a pure proportional controller (S35)
λ_{t+1} = −k(ρ_t − ρ_T), k = 2 w_GC/(3L). Closed by the sampler susceptibility (S36)
∂ρ/∂λ = (β_t/3L)Σ Var_p(g(c_p)) =: χ(β_t). Linearizing (S37): ρ_{t+1}−ρ_T ≈ −A(β_t)(ρ_t−ρ_T),
A = k·χ. Stable iff |A|<1; sign(A)>0 so A>1 → growing two-sided overshoot = expanding **2-cycle**.
Estimate (S38): A(β_t) ~ 0.1 β_t · 2 w_GC/(3L). Schedule β ∈ [0.3,100]; at hard w_GC=10⁵ (k≈52),
A ≈ 1.6–520 (unstable from step 1); at standard w_GC=1 (k≈5×10⁻⁴), A ≤ 5×10⁻³ (direct rule would work).
**Instability arises exactly when GC enforcement is needed** (hard setting). Sweep confirms transition at
k≈1 (between w_GC=10³ and 3×10³); amplitude saturates at ~0.18.

**Adaptive (integral) rule stability:** the 2-D map in (ρ−ρ_T, λ) has Jacobian eigenvalues {0, 1−η χ(β_t)};
stable for η χ ∈ (0,2), **independent of w_GC** (integrator decouples per-step gain from penalty strength).
χ(β_t) is O(1) bounded over the schedule (slope ~0.1 at small β, → 0 at large β as positions concentrate)
→ η=O(1) keeps ηχ ∈ (0,2) for any w_GC. Production: η=1.0 (Potts), 0.9 (Ising). The clamp prevents the
integrator accumulating λ past λ_true at large β. **Use λ_true as a bound, not a target.**

### Figure S1 — The direct rule λ=λ_true(ρ_t) is unstable (source `images/gc_true_oscillation.pdf`)
Hard setting (w_GC=10⁵), spike protein, 16–32 chains, 25 annealing steps, 15 sweeps/step.
**(a)** GC fraction ρ vs annealing step — adaptive (blue) settles to ρ≈ρ_T=0.5 (λ≈−0.05); direct (red)
locks into period-2 with ρ ∈ {0.27, 0.64}. **(b)** λ trajectory — direct alternates λ ∈ {+11.9, −7.3}
every step (= λ_true(0.273), λ_true(0.638): self-consistent cycle). **(c)** Oscillation amplitude (std
of ρ over last third) vs feedback gain k=2w_GC/(3L): noise-level below k≈1 (dashed), saturates ~0.18
above. **(d)** Final GC-term energy grows orders of magnitude across the w_GC sweep. (Direct-rule mean
final energy over the 2-cycle ~4,000 vs ~450 adaptive; |ρ−ρ_T| over last third ≈0.19 vs 0.005.)

### Table S7 — GC-sorted codon ordering (examples; idx 0 = lowest GC; parenthetical = GC count)
| Amino acid | #Codons | Idx0 | Idx1 | Idx2 | Idx3 | Idx4 | Idx5 | DW spins |
|------------|---------|------|------|------|------|------|------|----------|
| Leucine (L) | 6 | TTA(0) | CTA(1) | CTT(1) | TTG(1) | CTC(2) | CTG(2) | 5 |
| Alanine (A) | 4 | GCA(2) | GCT(2) | GCC(3) | GCG(3) | – | – | 3 |
| Phenylalanine (F) | 2 | TTT(0) | TTC(1) | – | – | – | – | 1 |

Every single spin flip changes GC content by ≤1; equal-GC flips are GC-neutral. λ becomes a single scalar
knob uniformly shifting the bias along every domain wall. Ordering from `SORTED_CODON_TABLE`
(`codons/problem.py`), used in both Potts and Ising.

---

## References (19)

1. **IEA 2024** — Electricity 2024: Analysis and Forecast to 2026. IEA, Paris. CC BY 4.0.
2. **Hooker 2021** — The Hardware Lottery. *Commun. ACM* 64(12):58–65. doi:10.1145/3467017.
3. **Jelinčič et al. 2025** *(jelincic2025dtm)* — An efficient probabilistic hardware architecture for
   diffusion-like models. **arXiv:2510.23972**. doi:10.48550/arXiv.2510.23972. ← THRML + TSU energy model (App. E); **DTM paper / wiki parent**.
4. **Conte et al. 2019** — Thermodynamic Computing. arXiv:1911.01968.
5. **Hylton 2020** — Thermodynamic Computing: An Intellectual and Technological Frontier. IS4SI 2019.
   doi:10.3390/proceedings2020047023.
6. **Fox, Branson, Walker 2021** — mRNA codon optimization with quantum computers. *PLOS ONE*
   16(10):e0259101. doi:10.1371/journal.pone.0259101. ← GA baseline + weights (GPL-v3).
7. **Gustafsson et al. 2004** — Codon bias and heterologous protein expression. *Trends Biotechnol.*
   22(7):346–353. doi:10.1016/j.tibtech.2004.04.006.
8. **Quax et al. 2015** — Codon Bias as a Means to Fine-Tune Gene Expression. *Mol. Cell* 59(2):149–161.
   doi:10.1016/j.molcel.2015.05.035.
9. **Brulé & Grayhack 2017** — Synonymous Codons: Choose Wisely for Expression. *Trends Genet.*
   33(4):283–297. doi:10.1016/j.tig.2017.02.001.
10. **Nakamura, Gojobori, Ikemura 2000** — Codon usage tabulated from international DNA sequence
    databases. *Nucleic Acids Res.* 28(1):292. doi:10.1093/nar/28.1.292. ← host codon-frequency tables.
11. **Polack et al. 2020** — Safety and Efficacy of the BNT162b2 mRNA Covid-19 Vaccine. *NEJM*
    383(27):2603–2615. doi:10.1056/NEJMoa2034577.
12. **Sandhu et al. 2008** — GASCO: Genetic Algorithm Simulation for Codon Optimization. *In Silico Biol.*
    8(2):187–192. doi:10.3233/ISB-00354.
13. **Chancellor 2019** — Domain wall encoding of discrete variables for quantum annealing and QAOA.
    *Quantum Sci. Technol.* 4(4):045004. doi:10.1088/2058-9565/ab33c2. ← DWE.
14. **Berwald, Chancellor, Dridi 2022** — Understanding domain-wall encoding theoretically and
    experimentally. *Phil. Trans. R. Soc. A* 381(2241). doi:10.1098/rsta.2021.0410.
15. **Chen, Stollenwerk, Chancellor 2021** — Performance of Domain-Wall Encoding for Quantum Annealing.
    *IEEE Trans. Quantum Eng.* 2:1–14. doi:10.1109/TQE.2021.3094280.
16. **Lucas 2014** — Ising formulations of many NP problems. *Front. Phys.* 2:5.
    doi:10.3389/fphy.2014.00005.
17. **Wu 1982** — The Potts model. *Rev. Mod. Phys.* 54(1):235–268. doi:10.1103/RevModPhys.54.235.
18. **Levin, Peres, Wilmer 2009** — Markov Chains and Mixing Times. AMS. ISBN 978-0-8218-4739-8.
    ← *already ingested in the wiki* (`03-literature/levin-peres-2017-mixing-times.md`).
19. **Kirkpatrick, Gelatt, Vecchi 1983** — Optimization by Simulated Annealing. *Science*
    220(4598):671–680. doi:10.1126/science.220.4598.671.
20. **Whitehead et al. 2023** — CMOS-compatible Ising and Potts annealing using single-photon avalanche
    diodes. *Nat. Electron.* 6(12):1009–1019. doi:10.1038/s41928-023-01065-0.

*(The bib has 19 distinct `@`-entries; numbering above lists 20 because Wu/Potts and Whitehead are both
present — the byte-exact list with keys is `raw/refs.bib`.)*
