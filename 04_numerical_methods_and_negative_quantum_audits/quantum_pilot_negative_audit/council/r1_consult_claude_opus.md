# Independent assessment: does quantum computing help the Gaia DR4 Frontiers program?

**Short answer: no, not for anything computed from the archived DR4 data.** Every track is limited by systematics, by too little data, by I/O, or by a classical solver that would beat any fault-tolerant machine for thousands of years. The best pilot to run today is a classical pilot plus a resource estimate. No QPU is needed. While checking your engine I also found real classical problems, and fixing them is worth more than any quantum experiment you could run.

**What I checked.** I read `scripts/p3_epoch_engine.py` in full and listed both project directories. I did not open the parquet files. I can't verify the citations dated after mid-2026, and none of my conclusions depend on them. The cost figures below are order-of-magnitude estimates, and each one says which inputs are measured and which are assumed.

---

## Q1: Track-by-track classification

Two cost models are used throughout, and Q2 derives them:

- **Classical cost per orbit template** (one trial combination of period, eccentricity and periastron time) in your engine: about 3×10⁴ floating-point operations for n ≈ 100 transits. Most of that is the Kepler solve, about 2×10⁴. The rest is projecting out the astrometric baseline and building the 4×4 Thiele–Innes normal matrix. On an H100-class GPU at about 10¹³ operations per second, that is about **3 ns per template**.
- **Fault-tolerant quantum cost per oracle call:** a reversible fixed-point version of the same Δχ² calculation, compute and uncompute, comes to about **3×10⁷ Toffoli gates**. I assume a deliberately generous **10⁶ Toffoli gates per second**, faster than the single-factory surface-code rates Babbush et al. 2021 assume. That gives about **30 s per oracle call**.

| Track | Class | Reason |
|---|---|---|
| **P1** Bright parallax zero-point / SH0ES | **(i) DEAD-END** | Systematics dominate. The four chain variants spread over 13.5 μas, against a statistical error of about 1–2 μas, so the model error is 5–10× the noise. The computation is a weighted regression over ~10⁵ stars and takes seconds. Also, your −12 to −16 μas Cepheid offset matches the EDR3-era Riess et al. (2021) result of about −14 ± 6 μas. It only counts as new if you show it is specific to DR4. **(iv), small:** a robustness bound over an ambiguity set of systematics models (DRO) is a legitimate sensitivity check. A hierarchical model with a Lindegren-style zero-point basis in G, ν_eff and β is the better main analysis. |
| **P2** Eccentric/multi-companion Keplerian search | **(ii) formally, (i) in practice** | Dürr–Høyer maximum-finding gives a √M query speedup within one star. The crossover is at **M\* ≈ 10²⁰–10²³ templates per star** (Q2). The largest physically motivated count is about 10¹² templates per star, even for brute-force 2-companion search. The speedup applies within a star only: you need an answer for every star, so the job is output- and I/O-bound across 10⁸–10⁹ sources. **(iv) gives the real gains** (see the findings below). |
| **P3** Mira photocentre convection | **(i) DEAD-END** for Q-HMM, quantum kernels and quantum reservoir computing | Each star has 40–120 irregular epochs. Separating convection from an orbit depends on the information in the data, not on model capacity. Quantum kernels on about 100 points are either classically simulable or suffer exponential concentration. The quantum memory advantage in Q-HMMs concerns how much state is needed to *generate* a process exactly, not *inference* from 100 noisy samples. **(iv):** your 1/f / two-level-system noise expertise maps onto celerite or CARMA Lorentzian power-spectrum models, the standard Harvey-function background used in asteroseismology. |
| **P4** Wide binaries, Newton vs QUMOND | **(i) DEAD-END** | **Correction:** ∇·[μ(\|∇Φ\|/a₀)∇Φ] = 4πGρ is **AQUAL**, not QUMOND. QUMOND (Milgrom 2010) is quasi-linear: two *linear* Poisson solves, ∇²Φ_N = 4πGρ then ∇²Φ = ∇·[ν(\|∇Φ_N\|/a₀)∇Φ_N]. A 256³ FFT solve takes under a second. With a nearly constant Galactic external field of about 1.7a₀, the problem reduces to a precomputed 2D force table. The inference is limited by information: Δln L = 0.39 from 366 systems, and the triple fraction and contamination priors dominate. A more precise ln Z changes nothing. |
| **4A** White dwarf gravitational redshifts | **(i) DEAD-END**, and not (iii) either | N = 5. You need spectra. Precision is limited by intrinsic line widths and the mass–radius relation, not by quantum limits on photon detection. |
| **4B** WD planet vs WD+WD | **(i)**; (iii) conceivable but unnecessary | The photocentre orbit measures a₀ = a(B−β), which mixes mass ratio and flux ratio. Break the degeneracy with RVs, the IR SED, or resolved imaging. For P = 1896 d and two ~0.6 M☉ white dwarfs, a ≈ 3.2 AU, about 60–160 mas at 20–50 pc. That is resolvable with classical AO, speckle or GRAVITY. Quantum mode-sorting is not needed. |
| **5A** Dark Radar ORBITAL_M1 | **(i)**, same as P2 | Scan-law aliases (51.9%) and LPV contamination are modelling problems, not search-speed problems. |
| **5C** Astrometric microlensing | **(i)** for computing; (iii) only long-term | Close-approach prediction is a spatial join (k-d tree or HEALPix), O(N log N) and I/O-bound. That defeats Grover's √(N·M) over unstructured pairs. Proxima-class deflections of about 0.5–1.5 mas are measurable with HST, VLTI or JWST. Quantum-network interferometry (Gottesman–Jennewein–Croke 2012; Khabiboulline et al. 2019) is decades away and not needed here. |

**A labelling problem.** SDP-DRO, Progressive Bottleneck and Top-K SAE are classical methods that happened to be used in a quantum lab. Calling them "quantum-inspired" is itself mild quantum-washing. I'd label them as classical.

### Classical findings from reading the engine (more valuable than any quantum idea)

1. **The Stage-1 frequency grid is critically undersampled** (`C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207\scripts\p3_epoch_engine.py:22`).
   - The step is Δf = 5.56×10⁻⁴ d⁻¹ ≈ 1.1/T for T ≈ 2008 d. That is about one sample per resolution element; the usual guidance (VanderPlas 2018) is 5–10.
   - A signal halfway between grid points is off by δf·T ≈ 0.56. For near-uniform sampling it keeps only about sinc²(π·0.56) ≈ **31% of its Δχ²** in Stage 1. The average loss over offsets is about 30%.
   - The ±0.4Δf refinement (line 139) helps only if the true peak survives into the top 5, so weak, near-threshold signals are the ones lost.
   - Your 98.8% injection recall may come from the injected amplitude distribution, not real sensitivity. Test it by injecting at f = f_grid + Δf/2. This takes about an hour.
2. **Eccentricity stops at e = 0.70 with 16 phases** (lines 24–25). The periastron passage occupies roughly (1−e)^{3/2} of the orbit, so e = 0.9 needs about 5× more phase samples and e = 0.95 about 15×. Use metric-based template placement. Classically this costs only about 10× more.
3. **The tail is calibrated with only 300 nulls** (q99 = 14.46). This is the real weakness in P2's false-alarm rates. It is fixable classically (Q2c).

---

## Q2: Testing the surviving quantum ideas against classical baselines

**(a) Grover / Dürr–Høyer maximum-finding for the eccentric orbit search (P2/5A)**

The oracle gets no QRAM problem for free and no help from one either. For a single star, the n ≈ 100 transits are classical constants that a reversible loop streams through. Data loading is not the bottleneck; arithmetic is.

Toffoli count per oracle call, at b ≈ 24 bits and one b-bit multiply ≈ b² ≈ 600 Toffolis:
- Kepler solve with 5 Newton iterations (polynomial sin/cos and a division): about 5×10⁴ per transit.
- Accumulating ZᵀZ, QᵀZ and Zᵀr: about 1.5×10⁴ per transit.
- Over 100 transits: about 6.5×10⁶.
- The 4×4 quadratic form: about 10⁵.
- Uncomputing the per-transit workspace plus the whole-oracle inverse: about 4× overall.
- **Total: about 3×10⁷ Toffolis.**

Logical qubits: about 2–3×10³ with streaming accumulators. At surface-code distance d ≈ 29, that is about 5×10⁶ physical qubits plus magic-state factories.

The crossover condition is c·√M·(30 s) = M·(3 ns), so √M\* = c·10¹⁰:

| Query constant c | M\* (templates per star) | Quantum wall-clock at crossover, per star |
|---|---|---|
| π/4 (known threshold, best case) | 6×10¹⁹ | about 6,000 years |
| 22.5 (Dürr–Høyer bound) | 5×10²² | about 5 million years |

At realistic M:

| Problem | M | Classical | Quantum |
|---|---|---|---|
| 1 companion, high-e | 10⁶ | 3 ms on GPU | 6.5 h to 8 days |
| 2 companions, brute force | 10¹² | 6×10³ s on GPU | 1.5 to 43 years |
| 2 companions, prewhitening + local refinement (the method everyone actually uses) | — | about 10 ms | — |

**Verdict: DEAD-END, by 7–10 orders of magnitude.** This is the worst case in the Babbush et al. framework: a classically cheap oracle with only a quadratic speedup. Using the exact Find-Any constants from your own Lean work moves M\* by at most about 10³, so the verdict is robust.

Two more problems with the quantum side:
- The **Long zero-failure algorithm needs the exact number of marked items.** In maximum-finding that number is unknown, so the algorithm doesn't apply directly.
- **Grover returns only the argmax.** Your pipeline needs the whole Δχ² surface: second-peak ratios, alias checks and the inputs to the false-alarm calibration.

**(b) Quantum amplitude estimation for false-alarm calibration at p = 10⁻⁷ to 10⁻⁹ (and for the P4 Bayesian evidence)**

At p = 10⁻⁹ with 10% relative error, QAE needs about π/(ε√p) ≈ 10⁶ iterates. Each iterate needs:
- coherent preparation of a 100-dimensional heavy-tailed noise state: about 10⁶ Toffolis;
- a coherent test of "is any template above threshold?": at best a nested √M search, about 3×10¹⁰ Toffolis.

That totals about 6×10¹⁶ Toffolis, or about 2,000 years per star.

The classical alternatives:
- **Adaptive multilevel splitting:** 10³ particles × ln(10⁹) ≈ 2×10⁴ engine runs × 3 ms ≈ **60 s on a GPU**.
- **Baluev-style analytic bounds:** microseconds.
- The false-alarm rate depends only on the sampling pattern and the noise model. Patterns are set by the scanning law, so you can calibrate per HEALPix pattern class (about 10⁴ classes), not per star.

QAE's quadratic advantage is over *naive* Monte Carlo. Against importance sampling or splitting, the comparison reverses.

**The deeper reason this is a dead end:** a false-alarm rate of 10⁻⁹ is limited by the noise model, not by computation. Scan-correlated errors, attitude spikes, LPVs and AEN dominate the far tail, and no algorithm fixes a wrong noise model. Use FDR control across stars, not per-star Bonferroni at 10⁻⁹. The same argument kills QAE for the P4 evidence.

**(c) Q-HMM, quantum kernels or quantum reservoir computing for P3: DEAD-END** (Q1). The fix is physical:
- Gaia's chromatic correction assumes a fixed per-source colour (ν_eff), but a Mira's colour changes a lot over its pulsation cycle. That predicts along-scan residuals correlated with photometric phase.
- Model per star: residual = Kepler orbit + β·Δcolour(t) + a celerite SHO/Matérn GP term. Compare models by cross-validated predictive likelihood.
- The epoch photometry you need, `prog3_ep_pho_raw.parquet`, is already in `data/`.

**(d) Non-uniform QFT / QSP for the uneven Gaia sampling: DEAD-END.** With n = 100 and 10³ frequencies, the classical calculation is about 10⁵ operations, i.e. microseconds. A quantum NUQFT outputs a quantum state, and reading out a periodogram needs O(N_f/ε²) shots. That is the readout barrier.

---

## Q3: Is there an honest pilot worth running today?

**For a hardware or emulator pilot: NO.** Your requirement 2, a "real, non-toy hardware experiment," cannot be met:
- The smallest oracle that genuinely does arithmetic (not a lookup table), at b = 8 bits, one transit and a 3-qubit template index, needs about 60–100 qubits. Tuna-9 has 9 and H2 has 56.
- 427 eHQCs buys roughly 10 jobs of 1,000 shots for a ~12-CZ circuit.
- Anything that fits is a toy by more than 10³ in qubits and more than 10⁶ in gate count.
- A "Grover over 8 templates" circuit with a precomputed oracle encodes the classical answer. It carries zero information about Gaia or about the crossover. Don't spend the eHQCs on this.

**For a resource-estimation plus classical pilot: YES.** Proposed name: *P2-XOVER*.

1. **Real stars:** BD-13 103, van Maanen 2 (91 transits), one `p7_v4` null, and one Mira. Use their actual n, σ and scan angles.
2. **Measured classical baseline:**
   - Vectorise the frozen engine in torch with 5–10× frequency oversampling, e up to 0.95, and metric-placed phases.
   - Measure templates per second on your hardware. Do not assume it.
   - Also run a coarse-to-fine variant.
3. **Measured bit width:** quantise the classical engine to b bits and find the smallest b that keeps argmax agreement ≥ 99% and |ΔΔχ²| < 1 on the real stars. This is a genuine empirical input from Gaia data.
4. **Reversible oracle and resource estimate:**
   - Write the Δχ² oracle in Q# or Qualtran.
   - Run the **Azure Quantum Resource Estimator locally**. It is free and uses no eHQCs.
   - Sweep b ∈ {8, 12, 16, 24} and n ∈ {1, 2, 4, 8}, fit scaling laws, and extrapolate to the real n and b.
5. **Correctness without a QPU:** a Toffoli/CNOT/X oracle is a classical reversible permutation. Simulate it bit by bit on basis states for every template of a small grid on real star data, and compare against the float engine.
6. **Crossover:** compute M\* and wall-clock under three scenarios: a Babbush-like rate, 10⁶ Toffoli/s, and an absurd 10⁸ Toffoli/s. Do the same for QAE against splitting.
7. **The scientific payload (classical):**
   - grid-midpoint injection audit (finding 1);
   - recall versus e up to 0.95 at fixed false-positive rate;
   - false-alarm calibration down to 10⁻⁷ by multilevel splitting on real scan patterns, checked against a Baluev-type bound and a generalised-Pareto fit to empirical tails from at least 2,000 real null stars;
   - the joint chromatic/GP/Kepler model for P3, aimed at the 64.7% LPV contamination.

What this delivers: a measured, not assumed, negative crossover result for quantum orbit search on real Gaia data, plus three classical upgrades that may change P2's sensitivity.

---

## Q4: Which prior assets to reuse

| Asset | Reuse? | Reason |
|---|---|---|
| Exact non-asymptotic Find-Any/Find-All bounds (marlon_joint_grover) | **Yes, for one purpose** | Replace the loose 22.5√M with exact constants so no reviewer can call the crossover a straw man. It moves M\* by at most 10³ and doesn't change the verdict. |
| 5-CZ / RCCX minimal-CZ synthesis | **No** | The diffuser on a ~20-qubit index costs about 20 Toffolis, against 3×10⁷ for the oracle, so optimising it changes the total by about 10⁻⁶. For arithmetic, use Gidney's standard logical-AND (4 T to compute, measurement-based uncompute). That is established practice, not a contribution. |
| XOR-QROM collision constants | **No** | There is no collision problem here, and per-star data needs no QROM. |
| Noise-aware Bayesian QAE / readout mitigation | **No** | No hardware run is justified. |
| Lean 4.16 | **Mostly no** | The verdict depends on empirical constants (Toffoli rate, flop rate, b), not on algebra. Formalising "√M\* = c·K, so M\* = c²K²" is about 20 lines and decorative. Don't count it as a result. Exhaustive classical simulation verifies the oracle more cheaply than Lean would. |
| 1/f / TLS spectator metrology | **Yes, as a classical skill transfer** | Lorentzian/Harvey power-spectrum modelling of irregular time series maps directly onto celerite or CARMA for Mira convection (P3). |
| SDP-DRO | **Small** | Worst-case zero-point interval over the systematics ambiguity set in P1, as a sensitivity bound next to a hierarchical model. |
| Progressive Bottleneck / Top-K SAE | **No** | The labelled sets (51 NSS orbits, a few hundred Miras) are far too small. Physics features plus a GP beat them. |
| Q-HMM / Karpelevič witness | **No** | Eigenvalue witnesses from 40–120 irregular noisy samples would have meaningless variance. |

---

## Q5: Pre-registered gates

Freeze all of these before running any code.

- **G1, oracle correctness:** the bit-level simulated reversible oracle matches the float64 engine on 100% of templates of the frozen small grid, on all four real stars, within the quantisation tolerance from step 3. Fix it if it fails, and make no claims until it passes.
- **G2, no lookup oracles:** any circuit whose oracle is a truth table of classically computed results is barred from the words "speedup," "Gaia," "astrometry" and "search." Violating this voids the report.
- **G3, P2 crossover dead-end:** use the most quantum-favourable parameters (10⁶ Toffoli/s, the exact Lean Find-Any constant, zero QRAM cost, measured b, measured classical throughput). If M\* > 100 × 10¹² templates per star, or the quantum wall-clock at the physical M exceeds the classical by more than 10³, record **DEAD-END (Grover orbit search)**. My prediction is a gap of 10⁷–10¹⁰.
- **G4, QAE false-alarm dead-end:** if the QAE Toffoli time at p = 10⁻⁹, ε = 0.1 exceeds the *measured* multilevel-splitting GPU time by more than 10³, record **DEAD-END (QAE false-alarm rates)**. Do the same for P4 evidence against measured nested-sampling time.
- **G5, classical sensitivity (the real result):**
  - Grid upgrade: midpoint injections must show at least a 10-percentage-point recall gain at fixed null false-positive rate. The rate is recalibrated on at least 2,000 nulls, and the null trigger rate must stay within the binomial 95% bound of 1.29%.
  - High-e upgrade: at least 15 points of recall gain for e ∈ [0.8, 0.95].
  - Any new real trigger must pass the frozen alias veto, an LPV veto, and the splitting-based false-alarm rate at its pre-registered level.
  - If neither upgrade passes, report that the frozen engine was adequate. That is a valid outcome.
- **G6, P3 chromatic model:** the chromatic-plus-GP model must beat Kepler-only by a cross-validated Δlog predictive density above 5 on at least 50% of Miras. The same statistic applied to the G-matched compact controls must stay at or below 5% (the false-positive check). The LPV share of blind triggers must fall from 64.7% to at most 25% without losing NSS recall below 50/51.
- **Reporting rule:** every DEAD-END goes into the DDRA registry with its numerical ratio. The words "quantum advantage," "quantum-enhanced" and "quantum-inspired" may not appear for any classical deliverable.

---

**Bottom line:** for this program the quantum question is settled by arithmetic, not by experiment. A quantum machine loses on P2 by at least 10⁷ per star, and every other track is limited by systematics, too little data or I/O. The research value is in four classical fixes:
- the undersampled frequency grid;
- the e ≤ 0.7 cap;
- the 300-null tail calibration;
- the missing time-variable colour term for Miras.

Run P2-XOVER as resource estimation with no QPU, record the dead ends with their numbers, and put the effort into those fixes.
