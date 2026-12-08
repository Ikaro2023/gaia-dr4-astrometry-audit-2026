# IMMUTABLE DUAL BLIND AUDIT BUNDLE: Gaia DR4 x Quantum Computing Pilot (2026-12-08)

- **UTC:** 2026-12-08T07:03:11Z
- **Pre-Registration Lock SHA-256:** `2e51f10b3a4fe6f1082aa1686b528ed45f304d125387b30d00a7b3095d0d0c4e`
- **Binding Governance Decision (ZERO OVERRIDES — 100% Unanimous Claude Opus + ChatGPT `gpt-6.1-sol`):**
  1. **`DEAD-54` (`MEASURED_NEGATIVE`):** Grover/Durr-Hoyer FTQC Gaia DR4 Eccentric Orbit Search fails the registered 10x robust speedup criterion under stated resource/baseline models (at 10^6 Toffoli/s compute-only: 1.84x slower than measured local CPU at M=10^12; at 10^6 T/s Gidney 4-T: 7.37x slower than local CPU and ~5,610x slower than assumed H100; M*_CPU=5.43e13, M*_H100=3.14e19 in T/s).
  2. **`DEAD-55` (`MEASURED_NEGATIVE`):** FTQC QAE for extreme-tail Gaia DR4 FAP (p=1e-7..1e-9) loses to measured classical Adaptive Multilevel Splitting (0.23 s/rep at p=1e-7; 0.30 s extrapolated at p=1e-9) by ~10^7-10^9x under Gaussian simulator assumptions; simulator tails do not validate real Gaia instrumental tails.
  3. **`PROVISIONAL` (`DEVELOPMENT_REVIEW`) — NO BLANKET GATE PASSES:**
     - **H2-1E Prepaid-QROM+Comparator:** Protocol deviations explicitly recorded (8 templates executed instead of locked 16; 42.75 free eHQCs billed vs locked 40.0 cap; emulator not QPU; classically precomputed scores & known K for Long); descriptive modified result 165/192 = 85.94% (+54.69 pp over uniform, 8/8 positive, within-shot SE 2.28 pp).
     - **Tuna-9 Real QPU (40,960 shots, 5 jobs 1810309..1810346):** NEGATIVE/INCONCLUSIVE on single-iter Gaia min-CZ (Job 1810312: 12.13% vs 12.5% ideal / 13.83% biased null, underperforming 24-CZ SWAP 18.04%); synthetic K=2/8 witness 73.33% (Job 1810346); +95.6 deg/CCZ q[1] Z-drift downgraded to unverified post-hoc hypothesis.
     - **Classical P2 v5:** G6-P2 FAILED registered >=5 pp detection recall (+2.20 pp midpoint, +1.70 pp high-e); keep frozen v4. (+8.70 pp high-e period recovery is non-preregistered secondary metric.)
     - **Classical P3 Mira GP:** G6-P3 FAILED as pre-registered (12/12 Cepheids exceeded M3-M1 > 5). Exploratory M3-M2 discriminant (15/17 Miras vs 1/12 Cepheids, two-sided MW p=8.90e-5, AUC=0.9363 on N=29 stars / 2,307 transits) requires fresh color-span-matched validation.

## PART A — SHA-256 MANIFEST (`MANIFEST_PILOT.sha256`)
```text
2e51f10b3a4fe6f1082aa1686b528ed45f304d125387b30d00a7b3095d0d0c4e  pre_registration/PILOT_PREREGISTRATION_LOCK.json
8dddc6725c3773ba1b0a990dad426085550da99240284e3ea4acbc43bc612b30  lean/GaiaQuantumCrossoverAndLong.lean
181b95775b3dab754f819987a04eb1a36be344b7602263e191c280037b7e3a7a  results/01_hexagonmath_survey.json
6117d2dbd3bd3961f230e57b0e4ecdea6c8720dc7d3968a9827d9c27219b46f8  results/04_p2_xover_quantization_ftqc_ams.json
3566d7e95d794d9da081a4f1c4dd1187ae4dc333024bc46726967552e4ee7dd5  results/05_classical_gaia_dr4_upgrades.json
5766293de32d2970827f49263f62b86e70fb83264f7ae29f0f474d5a9b87c5f1  results/06a_8_gaia_score_tables.json
8769d28275f53d8afc437acda93eedd63ca5e7fb6fd03b05e78bac4f7af50334  results/06c_h2_and_tuna9_manifest.json
c5fc6b02e14eb0a8ffdb55e21dc3930622a60a6f5a859b758cde34bf2536e2ea  results/07_live_azure_h2e_8gaia_verified.json
6d67579dfe45807d00cc2d39233eaed653a8ca4644d914927c3379294470b82c  results/08_live_tuna9_5jobs_verified.json
5074d2714fc6f440637b869bedc3d06f7d6a791247f4a94c25c9081e98985a15  figures/fig1_gaia_quantum_xover_and_ams.png
5e1871568c2e87976cd26709e385506e8635f3922e6d7b9ac3b60ff51f881ded  figures/fig2_hardware_h2e_tuna9_and_p3_mira.png
```

## PART B — VERBATIM R1 CONSULTATION (CLAUDE OPUS)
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


## PART C — VERBATIM R1 CONSULTATION (CHATGPT gpt-6.1-sol)
**My verdict: there is no credible NISQ acceleration for this program. There are two conditional FTQC query advantages worth costing: Keplerian template search and amplitude estimation of a fully specified simulation probability. Neither currently establishes a practical advantage over strong classical methods.**

**YES to one tightly scoped pilot:** a classical search and FTQC resource audit, with a real-data, explicitly prepaid-QROM hardware experiment. Its scientific value would be measuring the barriers and improving the classical search. A claim of end-to-end quantum acceleration would be prohibited.

I performed exactly two read-only checks: an unsuccessful memory-index search and a read of `scripts/p3_epoch_engine.py`. I did not access `council/`. I treat the dossier’s datasets, literature descriptions, hardware balances and earlier results as supplied claims, not independently verified facts. In particular, I do not endorse the supplied 2026 references merely because they appear in the dossier.

## Q1 — Track-by-track triage

The categories overlap: a track can be a present-day computing dead-end while admitting a conditional future query advantage.

| Track | Assessment | Reason and useful alternative |
|---|---|---|
| **P1: parallax ZP and \(H_0\)** | **(i) Quantum-computing DEAD-END; (iv) classical transfer** | The limiting uncertainty is calibration transport across color, magnitude, crowding and stellar populations. Faster fitting cannot identify an unmeasured confounder. The principal fit has only three parameters. Use spatially blocked validation, influence analysis, hierarchical calibration and explicit sensitivity bounds. |
| **P2: eccentric orbit search** | **(ii) Conditional FTQC survivor; (iv) classical transfer** | Grover/BBHT can find a threshold-exceeding template using \(O(\sqrt{M/K})\) coherent oracle calls for \(K\) marked templates; Dürr–Høyer finds a minimum/maximum in expected \(O(\sqrt M)\) calls. The oracle must calculate the actual astrometric statistic reversibly. No present hardware advantage. |
| **P3: Mira convection** | **(i) Quantum classifiers/Q-HMM as an advantage claim: DEAD-END; (iv) classical transfer** | Approximately 40–120 observations per star, chromatic confounding and weak physical identifiability favor classical generative models. Quantum state compression does not supply missing color-dependent calibration or new temporal information. |
| **P4: wide binaries** | **(i) Near-term quantum PDE/evidence proposals: DEAD-END; (ii) conditional ensemble-estimation advantage; (iv) classical transfer** | QAE can accelerate a specified expectation if the entire random generator, solver and observable are coherent. That prerequisite is substantial. Triple demographics, completeness and model discrepancy remain inference limits. |
| **4A: isolated WD gravitational redshifts** | **(i) Archival quantum computing DEAD-END** | Five objects and inadequate spectroscopy are a data limitation. Additional spectra, calibration and atmospheric/binary modeling matter. Quantum computing cannot increase the sample. |
| **4B: WD planet census** | **(i) Present quantum proposal DEAD-END; (iv) classical transfer** | Sixteen systems do not justify quantum infrastructure. Planet versus unequal-flux WD+WD is primarily a model-identifiability problem. Additional RV, spectroscopy or resolved observations can break degeneracies. |
| **5A: dark radar / ORBITAL_M1** | **(ii) Only the inherited P2 search; (iv) classical transfer** | Quantum search does not distinguish an alias, Mira or blending artifact from a dark companion. It can accelerate finding high scores under a model, including incorrect models. |
| **5C: microlensing predictions** | **(i) Quantum-computing DEAD-END; (iv) classical verification** | Propagating 264 trajectories and minimizing angular separations is small classical work. Lens/source astrometry and follow-up dominate. Grover over an artificially large time grid would manufacture a bottleneck. |

**Category (iii), quantum sensing:** future optical receivers, interferometry and possibly improved precision instruments belong to a different experimental program. They cannot recover optical quantum information from archived AL measurements. None is a computing benefit for these DR4 tables.

Two corrections matter before resource estimation:

1. **The displayed modified Poisson equation is AQUAL-type, not the usual QUMOND formulation.** QUMOND instead uses
   \[
   \nabla^2\Phi_N=4\pi G\rho,\qquad
   \nabla^2\Phi=\nabla\cdot\left[\nu(|\nabla\Phi_N|/a_0)\nabla\Phi_N\right].
   \]
   Boundary conditions implement the external field. This often permits classical Poisson-solver machinery rather than a generic nonlinear solve. A quantum proposal cannot be costed against the wrong classical problem.

2. **The current P2 engine is not an exhaustive eccentric search.** The inspected code evaluates 300 circular templates and \(5\times3\times3\times16=720\) eccentric refinements: **1,020 score evaluations per star**. Its eccentric solver takes five Newton steps without a convergence check; the linear fit uses regularized normal equations. “Exact” here does not mean a certified Kepler solution, stable unregularized WLS or global optimum.

At high eccentricity, these distinctions become consequential.

## Q2 — Try to kill the surviving proposals

### A. Grover / Long / minimum-finding for Keplerian search

For one fixed star, define the actual oracle as

\[
O_\tau:|j\rangle\longmapsto
(-1)^{[S_j\ge\tau]}|j\rangle ,
\]

where \(j\) indexes a frozen template bank and \(S_j\) includes baseline projection, eccentric-anomaly calculation, linear fitting and the specified score.

**Comparing one classical score with one quantum “query” is invalid.** A quantum query includes computation, comparison and uncomputation, plus access to the star’s observations.

For a deliberately favorable illustrative comparison, assume:

- classical throughput \(R=10^6\) template scores/s on the selected workload;
- one complete reversible oracle costs \(10^8\) T gates;
- effective sustained throughput is \(10^6\) T gates/s;
- no additional sequential-depth or communication penalty.

Thus \(t_Q=100\) seconds per oracle. These are **scenario assumptions, not measured resource estimates**. An eccentric oracle could fall outside them substantially.

For a unique marked item, ordinary Grover uses approximately \(0.785\sqrt M\) queries at its favorable stopping point:

| Templates \(M\) | Classical exhaustive time | Grover queries | Quantum time at 100 s/query |
|---:|---:|---:|---:|
| \(10^6\) | 1 s | 785 | 21.8 hours |
| \(10^{10}\) | 2.8 hours | 78,540 | 90.9 days |
| \(10^{12}\) | 11.6 days | 785,398 | 2.49 years |

These figures exclude reliability amplification and are not Dürr–Høyer runtime estimates.

The favorable exhaustive-search crossover is

\[
M_\times \simeq (0.785Rt_Q)^2
            \simeq 6.2\times10^{15}.
\]

Changing classical throughput to \(10^5\)–\(10^7\) scores/s moves that crossover to approximately \(6.2\times10^{13}\)–\(6.2\times10^{17}\). All require actual benchmarking.

**Classical structure can kill the remaining advantage.** If hierarchical methods evaluate only \(M_{\rm eff}\) templates, the relevant condition is

\[
0.785\sqrt M\,t_Q < M_{\rm eff}/R,
\]

not a comparison with an unnecessarily exhaustive \(M/R\). Classical methods should include variable projection, adaptive eccentricity/periastron coverage, harmonics, batched linear algebra and multistart optimization. For two companions, exploit separable components and structured joint refinement, while testing cases where sequential fitting fails.

“NO FFT applies” is too absolute. A single FFT does not solve arbitrary eccentric astrometry, but harmonic expansions and NUFFT-assisted screening can still reduce classical work. Their recall must be measured.

**Find-all is less favorable than finding one object.** For \(K\) marked templates, enumeration has roughly \(\sqrt{MK}\) query scaling before verification and output costs. Recovering a posterior or many modes is a different task from finding one threshold crossing.

**Long search does not remove these barriers.** Exact success requires the appropriate marked fraction and precise phases. Unknown \(K\), arithmetic errors and noisy rotations invalidate an unconditional “zero-failure” claim.

**Resource ceiling:** a 20–40-bit arithmetic implementation might require hundreds to thousands of logical qubits, depending on storage, arithmetic and recomputation. This is a planning range, not a compiled result. A streaming design may reduce qubits while increasing depth. Physical qubits require a separate code-distance, connectivity and magic-state-factory model.

**Verdict:** a genuine black-box query advantage survives. Practical superiority for Gaia remains unestablished and looks unfavorable for the supplied bank sizes.

### B. QAE for extreme-tail FAP

For Bernoulli probability \(p\), relative error \(\delta\), and constant success probability:

\[
N_{\rm MC}=O\!\left(\frac{1}{\delta^2p}\right),\qquad
N_{\rm QAE}=O\!\left(\frac{1}{\delta\sqrt p}\right).
\]

This rare-event form is more informative than quoting additive \(O(1/\varepsilon)\).

For \(\delta=0.2\):

| \(p\) | Naive MC, roughly one-standard-error precision | QAE scaling term, before constants |
|---:|---:|---:|
| \(10^{-7}\) | \(2.5\times10^8\) simulations | \(1.58\times10^4\) coherent calls |
| \(10^{-9}\) | \(2.5\times10^{10}\) simulations | \(1.58\times10^5\) coherent calls |

A normal-approximation 95% MC target adds approximately \(1.96^2\). With zero observed exceedances, a 95% upper limit is approximately \(3/N\): establishing \(p<10^{-9}\) requires about \(3\times10^9\) independent nulls under the specified model.

But the QAE state-preparation unitary must coherently:

1. Generate a null realization, including correlated/heavy-tailed errors.
2. Execute the complete search and selection procedure.
3. Flag the relevant event.
4. Support its inverse.

**It is not one likelihood evaluation.** A hypothetical 1,000-score null-search oracle at 100 seconds per score already takes about a day per coherent call, before null generation and other overhead. Tens of thousands of calls then imply decades.

Importance sampling or splitting may beat this decisively. Let classical variance reduction be \(F\), and coherent cost be \(\gamma\) times one classical null simulation. Ignoring constants, QAE beats the improved estimator only when

\[
\gamma F \lesssim \frac{1}{\delta\sqrt p}.
\]

At \(p=10^{-7}\), \(\delta=0.2\), the right-hand side is about 15,800. A variance reduction \(F=10^4\) leaves room for only \(\gamma\lesssim1.6\), an extremely demanding coherent implementation.

Baluev-type analytic tails are valuable where their assumptions apply; they do not automatically validate heavy-tailed correlated Gaia nulls. Importance sampling likewise needs diagnostic evidence of correct weights and coverage.

Most fundamentally, **QAE estimates a simulator’s probability. It cannot certify that the simulator describes Gaia’s extreme instrumental tail.**

**Verdict:** theoretical survivor, poor pilot choice and no current basis for a production advantage claim.

### C. P4 Bayesian evidence and QUMOND ensembles

QAE can estimate a bounded expectation after coherent prior preparation and likelihood/observable encoding. Evidence introduces additional difficulties:

- Tiny normalized evidence can make relative accuracy costly.
- Likelihood scaling and normalization enter the algorithm.
- Estimating \(\ln Z\) requires relative accuracy in \(Z\).
- A classical posterior sampler is not a free coherent state-preparation routine.
- Discretization, interpolation and solver errors propagate into the Bayes factor.

For independent small relative errors,

\[
\sigma_{\ln B}\approx
\sqrt{(\sigma_{Z_1}/Z_1)^2+(\sigma_{Z_2}/Z_2)^2}.
\]

Thus 20% errors in both evidences give approximately 0.28 uncertainty in log Bayes factor—already comparable to the supplied weak discrimination, before population-model uncertainty.

Classical multigrid/FFT Poisson solvers, tabulated external-field responses, surrogate models, common random numbers and importance sampling are formidable competitors.

**Verdict:** retain only an abstract conditional expectation-estimation possibility. Do not select P4 for the first quantum pilot.

### D. Q-HMM, quantum kernels, QRC and NUQFT

**Kill these as proposed Gaia acceleration routes.**

- A compact quantum memory model does not imply cheaper training, sampling or classification on classical records.
- Quantum kernels require state preparation and repeated measurement; the small per-star series makes a compelling advantage unlikely.
- Quantum reservoir experiments can demonstrate dynamics without demonstrating useful astrophysical inference.
- A NUQFT block encoding does not cheaply return all periodogram values. Preparation, normalization, conditioning and readout must be counted.

For P2/P3, compare GP/state-space models, photometry-conditioned chromatic terms, robust innovations and physically motivated orbit-plus-stochastic models. Evaluate on withheld stars and scan-law regimes, not randomly interleaved epochs.

## Q3 — The single best pilot today

**YES: run “Gaia eccentric-search completeness and honest quantum-oracle costing.”**

The full astrophysical search remains classical. The quantum experiment tests a clearly identified component on real-data-derived scores.

**An important boundary:** if “non-toy” means executing the full eccentric astrometric likelihood coherently on current hardware, my answer is **NO**. A 9-qubit QPU or the supplied emulator access does not make that credible. A restricted QROM experiment can nevertheless provide a substantive hardware-methodology result if its prepaid computation is disclosed.

### Scientific workload

Use actual archived epochs for:

- BD-13 103 as a recovery case;
- a frozen collection of matched null stars;
- a frozen collection of Mira/alias-contaminated stars.

Do not infer their availability or labels from this consultation; resolve them against the archive before registering the cohort.

Compare the canonical engine against a safeguarded, high-eccentricity classical search. Use actual timestamps, scan angles and uncertainties for injection experiments, explicitly separating synthetic injections from observed discoveries.

Measure:

- Recall versus eccentricity, phase coverage and signal strength.
- Loss from circular top-five screening.
- Numerical failures and score changes from the five-step Kepler solver and regularized normal equations.
- Runtime and validated template reduction from classical hierarchy.

This can produce useful Gaia methodology even if the quantum result is entirely negative.

### Resource workload

Specify the full oracle before compiling:

- Frozen score, precision and threshold.
- Explicit observation access.
- Safeguarded Kepler calculation.
- Stable linear algebra or a precisely defined regularized alternative.
- Comparison and complete uncomputation.

Compile representative arithmetic components and derive an auditable full cost. Report T count, T depth, Clifford work, logical qubits, QROM cost and factory assumptions separately. Do not extrapolate a complete likelihood from diffuser gate counts.

### Hardware/emulator workload

On H2-1E, use **16 candidate templates from each real-data star**:

1. Compute their scores classically and quantize them using a frozen rule.
2. Load a score table reversibly with QROM.
3. Compare against a threshold in-circuit.
4. Apply marking, uncompute the comparator/table and perform amplification.
5. Compare ordinary and phase-matched amplification where \(K\) is explicitly known.

A 4-qubit address register, 12–16-bit score register and comparator workspace plausibly fit within 56 qubits; the compiled allocation must confirm this.

Compare exact simulation, the physical-noise emulator, and the classical distribution. Test low and higher marked fractions. Count failures and all attempted jobs.

**This experiment costs the loaded-score oracle, not the Keplerian oracle.** It cannot validate full-search speedup. Its legitimate result is how reversible lookup, comparison, phase synthesis and noise affect amplification on scientifically derived score landscapes.

Tuna-9 can support a much smaller Boolean marking/diffuser diagnostic. It should not be presented as the main astrophysical computation.

Use a capped emulator budget, for example **no more than 40 eHQCs**, after confirming current availability and job costs. The supplied remaining balance is not a verified authorization or quotation.

## Q4 — What to reuse from the prior toolkit

| Asset | Direct reuse | Claim boundary |
|---|---|---|
| **Find-any/find-all bounds** | Distinguish finding one candidate, enumerating all candidates and identifying a maximum; expose constants and failure probability. | Check that the theorem’s oracle, parallelism and success definitions match the implementation. |
| **RCCX / relative-phase synthesis** | Optimize compute–mark–uncompute blocks and multi-controlled operations. | Relative phases do not universally cancel. Verify the complete composed unitary. |
| **5-CZ QEC construction** | Reuse compilation and verification techniques where applicable. | A minimal QEC circuit is not evidence that a Grover oracle or diffuser is minimal. |
| **QROM work** | Use lookup circuits, access-model discipline and applicable lower bounds. | Collision-finding constants do not transfer to orbit-search complexity. XOR lookup must be costed explicitly. |
| **Noise-aware estimation/readout tools** | Report raw and mitigated distributions; propagate calibration uncertainty. | Mitigation does not restore coherent depth or establish unbiased rare-event estimates. |
| **Lean 4** | Verify restricted circuit identities, query formulas, precision implications and crossover arithmetic. | A theorem about an abstract oracle does not verify Gaia calibration or the oracle’s physical implementation. |
| **Progressive Bottleneck** | Identify which feature groups explain orbit/alias/Mira discrimination on withheld stars. | Preserve chronology and selection boundaries; prevent leakage from labels or derived fit outcomes. |
| **SDP-DRO** | Stress-test calibration or classification against explicitly bounded nuisance shifts. | Robustness covers the registered uncertainty set, not arbitrary missing physics. |

I have not inspected these prior repositories. Reuse should therefore begin by checking theorem statements and circuit semantics, not relying on the dossier’s descriptions.

## Q5 — Six preregistered gates

**1. Provenance and blind cohort gate**

Freeze source identifiers, file hashes, transit selection, splits, template banks and thresholds before evaluating held-out results. Require **zero star overlap between training/tuning and held-out cohorts**.

Any undocumented selection change invalidates the blind result; report it as exploratory.

**2. Numerical oracle gate**

For the declared domain—initially, for example, \(e\le0.95\)—require:

- Kepler residual \(|E-e\sin E-M|\le10^{-10}\) radians for the reference solver.
- Maximum quantum/fixed-point score error \(\le0.01\) in the chosen \(\Delta\chi^2\) statistic.
- Zero threshold disagreements outside an explicitly registered \(\pm0.01\) ambiguity band in the exhaustive restricted test.

Failure means **DEAD-END for that oracle implementation**, pending a new precision/cost registration. Conditioning must be included; Kepler residual alone is insufficient.

**3. Astrophysical completeness gate**

Use at least **1,000 frozen injections** with \(0.7<e\le0.95\) on actual epoch schedules, stratified by phase coverage.

Claim a classical methodological improvement only if the new search improves recall by **at least five percentage points**, with a paired 95% interval excluding zero, at a frozen empirically calibrated false-trigger operating point. Withhold affected strata if numerical validation fails.

This is not a \(10^{-7}\) FAP calibration.

**4. Hardware-methodology gate**

Across at least **eight frozen star/threshold instances**, require:

- Ideal-circuit marked probability agrees with the exact reference to \(10^{-8}\).
- Noisy results show a positive aggregate marked-probability gain over uniform sampling with a prespecified 95% confidence procedure.
- At least six of eight instances have positive point-estimate gain.

Report raw and mitigated results separately and retain every attempted run. Failure means **DEAD-END for this hardware configuration’s amplification claim**. Passing establishes only restricted-oracle amplification.

**5. End-to-end crossover gate**

Require a projected quantum runtime advantage of **at least \(10\times\)** over the fastest validated classical baseline on the *same task*, including loading, oracle arithmetic, uncomputation, success probability, factories and output.

The advantage must survive a **\(10\times\) adverse change in either quantum cost or classical throughput**, tested separately. If it does not, classify the result as **no robust practical advantage demonstrated**. Report the crossover surface rather than selecting one favorable machine.

**6. Extreme-tail claim ceiling**

The pilot may make **no empirical \(p_{\rm FAP}\le10^{-7}\) claim** from a few hundred or thousand nulls.

For naive independent sampling with zero exceedances, apply the approximately \(3/N\) 95% upper limit. Any importance-sampling extension must separately validate weights, uncertainty and coverage. QAE on an assumed generator cannot pass a real-Gaia tail-validity gate.

**Recommendation:** execute this as a classical completeness study and quantum barrier measurement. Expect useful improvements in the former and a negative practical-speedup finding in the latter. That would be a successful, scientifically honest outcome.

No diary file was created: this session permits filesystem reads only. The consultation, checks, findings and proposed gates are recorded in this response, but the requested persistent project diary remains unwritten.

## PART D — VERBATIM R2 POST-PILOT AUDIT (CLAUDE OPUS)
# Round 2 adversarial referee report: Gaia DR4 × Quantum Pilot

**Scope.** I read the lock file, results 04, 05, 07 and 08, and the Lean file. To check specific claims I also grepped scripts `04`, `05b`, `06*`–`09`. I did not open `council/r2_*`, run any code, or compile the Lean file.

## Bottom line

- **Both DEAD-END verdicts stand**, but each needs corrections.
- **Two of the four "positive" headline results fail the gate as it was locked:**
  - **P3 (Mira GP):** it fails on the comparator that was pre-registered. It only passes because the comparator was switched after the results were seen.
  - **Tuna-9:** the one Gaia-derived single-iteration run on the real QPU did no better than random guessing.
- **The H2-1E result** is a modified Gate G5, not the locked G5. Two deviations: 8 templates instead of 16, and the eHQC cap was broken.

## A. Deviations from pre-registration (ranked)

| # | Deviation | Evidence on disk | Severity |
|---|---|---|---|
| 1 | **P3 comparator swapped from M3−M1 to M3−M2 after seeing results** | The lock's gate is `p3_min_mira_fraction_beating_kepler: 0.5` and `p3_max_compact_control_fp_rate: 0.1`, so the comparator is Kepler (M1). On M3−M1, Miras pass at 16/17 = 94.1%, but **Cepheids exceed 5 in 12/12 = 100%** (`frac_m3_beats_kepler_gt5: 1.0`), far above the 10% limit. **The locked P3 gate fails.** M3−M2 passes only narrowly: 1/12 = 8.3% (CEPH_72032 at +6.59). One more Cepheid over 5 would make it 16.7% and fail. | **Critical** |
| 2 | **H2-1E ran 8 templates per instance, not 16** | The lock says `n_templates_per_instance: 16`; 3-bit addresses were executed. The Lean docstring (l.5) and witnesses (l.105–112) still describe "K=4, N=16 on H2-1E", which is stale and inconsistent with what ran. | **High** |
| 3 | **eHQC cap broken, then relabelled "soft"** | The lock says `azure_ehqc_cap: 40.0` and "cap <= 40 eHQCs". Scripts `06b`, `06c`, `07` and `07b` all call it a "STRICT CAP" and say they are "strictly enforcing <= 40.0". The word "soft planning target" first appears in the archival script `07d` (l.92), after the spend. Also, `ehqc_before/after/spent` are hard-coded constants in `07d` (l.94), not live readings. The per-job sum 11.53 + 15.90 + 15.32 = 42.75 does check out. The claim that the cancelled 56Q job `e4a4c6a4` cost 0 eHQC has no supporting record in the archive. | **Medium**: a protocol breach, though the $0 cost cap was respected |
| 4 | **G3 used T/s where the lock specifies Toffoli/s** | The lock says `ftqc_toffoli_rates_hz`; the results use `T_rate_Hz` with T-counts of 4–8 T per Toffoli. At the locked 10⁶ **Toffoli**/s, the oracle takes 5.41 s, and the local-CPU ratio at M=10¹² is **1.84×, not 7.37×**. The quantum side is still slower, so the DEAD-END condition still holds. | Medium. Verdict unchanged, headline numbers inflated about 4× |
| 5 | **Tuna-9 Z-drift fit (+95.6°/CCZ, SSE 0.00554) is not reproducible** | These numbers appear in no results JSON and no analysis script. They exist only as a hard-coded figure title in `09_generate_pilot_figures.py:134,149`. The fit is in-sample: it is fitted to jobs 02+04 and then "predicts" the same 16 probabilities. | **High** |
| 6 | **P3 cohort shrank from 30 to 29 stars** | `n_matched_stars: 29`, caused by an unregistered `len(g) < 25` cut (`05b:206`). The per-star `n_tr` values sum to **2,307**, not the 2,328 claimed in the dossier. | Medium |
| 7 | **G4 p=10⁻⁹ AMS time is extrapolated but labelled "measured"** | `04:591–592` computes `t_ams = t(1e-7) × log(p)/log(1e-7)`, yet stores it as `t_classical_AMS_measured_s`. | Medium. Verdict unchanged |
| 8 | **P2 passed on a metric that wasn't registered** | The registered metric is recall gain ≥ 5 pp. It failed on both arms (+2.2 and +1.7 pp). The +8.7 pp period-recovery figure is a post-hoc secondary metric with no confidence interval. | Medium (framing) |

## B. Other substantive flaws

**G1 (quantization)**
- Each star was tested on only **68 templates**: 16 frequencies × e ∈ {0.25, 0.70} × 2 phases, plus the peak.
- No eccentricity above 0.70 was tested, even though the Kepler audit claims coverage up to e=0.98.
- `b_total = b_frac + 8` is an assumption (`04:224`, "up to ~128"), not a measurement. `ref_max_dchi2` reaches 380.8 (TYC) and 202.7 (BD-13), both beyond the ±128 range of 8 integer/sign bits. If any accumulator holds Δχ²-scale values, it overflows. The 28-bit figure and the T-counts that depend on it are unverified.

**G3 (crossover)**
- The H100 throughput (3.3×10⁸ templates/s) is **assumed, not measured**, so "measured crossover vs H100" is wrong.
- The dossier leaves out that at 10⁸ T/s the FTQC beats the **local CPU 13.6×** at M=10¹² (ratio 0.0737). It cites only the H100 comparison for the extreme clock speed.
- The verdict still holds because the dead-end condition is tied to 10⁶ Toffoli/s.

**G4 (AMS vs QAE)**
- The precisions don't match. The AMS quantile standard deviation is 0.72 Δχ². The empirical tail slope is about 0.46 in ln p per unit Δχ², so that is roughly **33% relative error in p**, against QAE's δ=0.2.
- AMS used only M=300 frequencies.
- The QAE margin is about 10⁸×, so neither issue changes the verdict.

**H2-1E**
- This is an emulator, with 24 shots per star.
- "Gain over uniform" is a weak null. Against ideal (0.918) the observed rate is 0.859, a 5.9 pp shortfall.
- Exact Long phase-matching **requires K in advance**. K comes from the classically precomputed scores, so this belongs in the G2 disclosure.
- The K=6/8 "rescue from Grover collapse" compares against a Grover run that was never executed. Blind random guessing already gets 75%.
- I2 is a scan-law alias, and amplifying it shows the circuit amplifies whatever the QROM marks.
- I verified the hit counts for I1, I5 and I8, and the aggregate Wilson interval [0.4906, 0.589].

**Tuna-9**
- **Job 02, the BD-13 single-iteration run with minimum-CZ compilation (the only Gaia-derived single-iteration instance), failed.** It hit 12.13% against 12.5% uniform. Against the empirical null of 13.83% from job 01, that is about **−3.2σ**, and the most frequent outcome was the wrong state (1).
- The minimum-CZ circuit (16 CZ, 12.1%) **did worse than** the SWAP-routed circuit (24 CZ, 18.0%). On this hardware that contradicts the claim that minimum-CZ compilation helps.
- The null run is itself biased: +3.6σ, with marginals falling monotonically from 0.138 to 0.112. So all z-scores against 0.125 are inflated. Against the empirical null: job 03 is about +7.3σ (not 15.2σ) and job 04 about +24.7σ (not 46.4σ).
- A coherent error of 95.6° per CCZ is implausibly large for a calibrated device. A phase-convention or compilation bug in the minimum-CZ CCZ fits the data equally well, and would also explain why minimum-CZ lost to SWAP.
- Job 05 is a synthetic K=2/8 instance, not Gaia data.

**P3 (Mira vs Cepheid)**
- `col_span` **separates the two groups perfectly**: the lowest Mira is 1.79, the highest Cepheid 1.52. A trivial colour-amplitude classifier gets AUC = 1.0, which beats the GP's 0.936. Nothing shows the GP term measures "convection" rather than colour, brightness or calibration differences between the classes.
- The pure-chromatic model *hurts* Miras (−4.14) even though they have the largest colour variation. That is physically backwards and suggests the model is misspecified.

**P1 (SDP-DRO)**
- At ρ_cov = 50, the worst-case interval [−0.16, +11.79] μas **includes zero**.
- The H₀ number is an unregistered sensitivity toy.

**Lean**
- **Theorem 3a is a tautology.** The conclusion is the hypothesis with brackets moved (`simpa using h`), and despite its name it is not an "iff".
- **Theorem 3b** proves the result only at M = 10¹², not "every M ≤ 10¹²"; the monotonicity step isn't proved. The 3b and 3c inputs are assumed numbers, and 3c's H100 figure is assumed. Lean certifies the arithmetic, not those inputs.
- **Theorem 2a** places the RCCX phases only on the |11x⟩ block. That is not the actual Margolus phase pattern. It checks two phase choices, not the general case.
- The executed circuits use an exact 8-CZ CCZ, not RCCX, so theorem 2a certifies nothing that was run.
- Despite the filename `…AndLong`, **there is no Long-algorithm theorem**.
- I have not verified "EXIT 0" or the axiom counts; no build log was inspected.

## C. Final DDRA verdict

| Entry | Verdict |
|---|---|
| Grover/Dürr–Høyer Gaia DR4 orbit search | **COMMIT DEAD-END**, with the Toffoli-unit correction |
| QAE extreme-tail FAP | **COMMIT DEAD-END**, limited to the white-noise simulator |
| H2-1E prepaid-QROM benchmark | **PROVISIONAL (DEVELOPMENT_REVIEW)**, tagged *"G5-AMENDED / PROTOCOL DEVIATION"*. Do not label it "PASS Gate G5". |
| Tuna-9 diagnostic | **NEGATIVE / INCONCLUSIVE**, not PROVISIONAL-pass |
| P3 2D-sky GP Mira discriminant | **G6-P3 FAIL as pre-registered**. M3−M2 becomes an **exploratory hypothesis** needing a fresh lock on an independent, colour-matched sample. |
| P2 v5 | **G6-P2 FAIL**. Keep frozen v4. |

## D. Mandatory verbatim caveats

1. **G3:** "The pre-registration specified FTQC rates in Toffoli/s; results were computed in T/s (4–8 T per Toffoli). At the pre-registered 10⁶ Toffoli/s the FTQC/local-CPU ratio at M=10¹² is ≈1.8×, not 7.4×. The DEAD-END condition is still met. H100 throughput (3.3×10⁸ templates/s) is an assumed figure, not measured. At 10⁸ T/s the FTQC would be ≈13.6× faster than our local CPU at M=10¹²."
2. **G4:** "The p=10⁻⁹ AMS wall-clock is extrapolated linearly in log(1/p), not measured. AMS precision (≈33% relative error in p) was not matched to the QAE target (20%). Both results apply only to a Gaussian white-noise simulator and make no claim about real Gaia instrumental tails."
3. **G1:** "Quantization was audited on 68 templates per star with e ≤ 0.70 only. The 8 integer/sign bits are assumed, not measured, and observed Δχ² values (up to 380.8) exceed the ±128 range."
4. **G5/H2-1E:** "PROTOCOL DEVIATIONS: (i) 8 templates per instance were executed instead of the pre-registered 16; (ii) 42.75 eHQCs were consumed against a pre-registered cap of 40.0 eHQCs, which pre-run scripts treated as strict and which was relabelled 'soft' only after the spend. Results come from an emulator (quantinuum.sim.h2-1e), not a QPU, with 24 shots per instance. All scores were classically precomputed, and exact Long amplification used classically known K. No Gaia speedup of any kind is claimed."
5. **G5/Tuna-9:** "On the real Tuna-9 QPU, the only Gaia-derived single-iteration instance (BD-13 103, min-CZ) performed at chance (12.1% vs 12.5% uniform; −3.2σ vs the empirical null). The minimum-CZ compilation underperformed the SWAP-routed circuit. Significance values against the ideal 12.5% are inflated by measured readout bias. The '+95.6°/CCZ q[1] Z-drift' is an unarchived, in-sample, post-hoc fit and an untested hypothesis; a compilation/phase-convention error has not been excluded."
6. **P3:** "The pre-registered P3 gate (M3 vs Kepler M1, compact-control FP ≤ 10%) FAILED: 12/12 Cepheids exceeded ΔLPD > 5. The M3−M2 comparison was selected after unblinding and is exploratory. 29 of 30 pre-registered stars were analysed (one removed by an unregistered n<25 cut; 2,307 transits). Group membership is perfectly separable by colour span alone, so the GP term is not shown to trace convection."
7. **P2:** "G6-P2 FAILED its pre-registered ≥5 pp recall criterion (+2.2 pp midpoint, +1.7 pp high-e). The +8.7 pp period-recovery gain is a non-pre-registered secondary metric. The single new v5 trigger (e=0.95, near the 91.3 d alias) is presumed spurious."
8. **P1:** "SDP-DRO is purely classical. At ρ_cov=50 μas² the worst-case zero-point interval includes zero. The H₀ figure is an unregistered sensitivity illustration."
9. **Lean:** "Lean results certify arithmetic over assumed or empirical inputs only. Theorem 3a is a tautology. 3b holds at M=10¹² only. The RCCX theorem uses a simplified phase model and does not cover the executed 8-CZ CCZ circuits. No Long-algorithm theorem is formalised. Build status was not independently reproduced."


## PART E — VERBATIM R2 POST-PILOT AUDIT (CHATGPT gpt-6.1-sol)
**Verdict: accept the two model-bounded `DEAD-END` entries; retain hardware diagnostics and the P3 discriminant as `PROVISIONAL / DEVELOPMENT_REVIEW`. Reject the dossier’s unqualified “G5 PASS” and “P3 PASSES G6” claims.**

I did **not** read `council/r2_*`. All work was read-only; the sandbox prevented saving the requested project diary.

The lock’s SHA-256 matches exactly:

`2e51f10b3a4fe6f1082aa1686b528ed45f304d125387b30d00a7b3095d0d0c4e`

All **10 input-file hashes** also match. Independently reconstructed cohorts contain **1,586 development stars, 628 held-out stars, and zero overlap**.

| Gate | Referee verdict |
|---|---|
| G1 | **Empirical quantization test reproduced**, with implementation limits below. |
| G2 | **Restricted component-benchmark disclosure acceptable**; no end-to-end speedup established. |
| G3 | **DEAD-END under the stated resource model**, requiring rate-unit correction. |
| G4 | **DEAD-END under the simulator/resource assumptions**, with precision and timing caveats. |
| G5 | **Modified experiment succeeds descriptively; original registered protocol not satisfied.** |
| G6 P2 | **Detection-gain gate fails:** +2.2 pp and +1.7 pp are below +5 pp. |
| G6 P3 | **Registered control-specificity gate fails:** 12/12 Cepheids exceed M3−M1 >5. M3−M2 is exploratory. |

**Raw-shot verification**

H2-1E decoding independently reproduces all eight stored histograms. Hits in instance order I1–I8 are:

`23, 19, 23, 22, 21, 17, 16, 24`, each out of 24.

Therefore:

- **165/192 = 85.9375%**
- Uniform expected total: **60/192 = 31.25%**
- Gain: **54.6875 pp**
- Reproduced pooled Wilson gain interval: **[49.0629, 58.9022] pp**
- **8/8 positive point-estimate gains**

That interval treats pooled observations as binomial. Instances have different success probabilities, and two or three stars share each packed shot. It is not an exact dependence-aware interval. Preserving within-shot dependence gives an approximate gain SE of **2.28 pp**; the positive result remains clear.

For Tuna-9, I independently extracted  
`address = q[1] + 2q[4] + 4q[6]`  
from every supplied nine-bit histogram entry:

| Job | Recomputed marginal counts, addresses 0–7 | Marked hits |
|---|---|---:|
| 1810309 | `[1133,1077,1085,1044,996,994,942,921]` | 1133/8192 |
| 1810312 | `[994,1455,723,1326,595,1031,638,1430]` | 994/8192 |
| 1810320 | `[1478,1080,638,1072,1327,908,550,1139]` | 1478/8192 |
| 1810329 | `[2414,869,824,834,660,789,704,1098]` | 2414/8192 |
| 1810346 | `[2926,3081,441,414,232,238,431,429]` | 6007/8192 |

All match the JSON exactly: **40,960 counts retained, with no count removal during marginalization**. For job 1810312, `P(q[1]=1) = 0.639892578125`.

The uniform-control marked-state frequency is itself biased: **13.8306% versus 12.5%**, exact one-sided binomial `p ≈ 0.000174`. Consequently, the advertised enormous “σ” values are nominal tests against ideal uniform sampling, not calibrated evidence of advantage.

**Lean verification**

I directly ran:

```powershell
& 'C:\Users\OFFICE3\.elan\bin\lean.exe' lean/GaiaQuantumCrossoverAndLong.lean
```

Lean **4.16.0 returned exit 0**. Source inspection and printed dependencies establish:

- **8 theorems; zero `sorry`, `admit`, custom axioms, or `Classical.choice`.**
- Four theorems are axiom-free.
- Two depend on `[propext, Quot.sound]`.
- Two depend on `[propext]`.

However, [the purported crossover “iff” theorem](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/lean/GaiaQuantumCrossoverAndLong.lean:199) merely reassociates an assumed integer inequality. It does **not** prove the advertised square-root equivalence. The concrete CPU/H100 inequalities certify arithmetic constants, not oracle implementation, measured throughput, or physical runtime.

The RCCX theorem proves the encoded **CCX–Z–CCX conjugation**, not unrestricted equality to the usual three-qubit CCZ. No general phase-matched Long theorem appears in this file.

Using an independent NumPy statevector engine, I additionally verified all eight seven-qubit QROM circuits, complete score loading on every address, clean uncomputation, and all five Tuna circuit ideal success probabilities and CZ counts.

**Material corrections and deviations**

1. **8 versus 16 templates is a substantive protocol change.** The lock explicitly requires 16 templates per instance. Band merging, three-bit requantization, threshold modification, and K-dependent Grover/Long selection change the benchmark. Keeping eight stars does not preserve the original G5 experiment.

2. **42.75 eHQCs violates the registered cap.** The [lock](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/pre_registration/PILOT_PREREGISTRATION_LOCK.json:12) says `40.0`, and G5 explicitly says “cap <= 40 eHQCs.” It does not say “soft.” The overrun is **2.75 eHQCs, or 6.875%**. Zero USD expenditure satisfies a separate constraint. The supplied billing numbers reconcile; the asserted native-ZZ cause is not independently established by those numbers.

3. **G3 changes Toffoli/s to T/s.** The JSON crossover arithmetic reproduces, but the lock specifies **Toffoli rates**, whereas the results use **T rates**. Under the particularly optimistic compute-only interpretation of `10⁶ Toffoli/s`, the CPU ratio at `M=10¹²` becomes **1.84**, rather than 7.37. The required 10× advantage still fails.

4. **“Compiled reversible oracle” overstates the evidence.** The resource function is an operation-count model, not an emitted and verified arithmetic circuit. The quantization simulation retains floating-point Kepler/trigonometry and linear solving between rounding steps; it does not certify bounded fixed-point overflow, every arithmetic intermediate, or reversible implementation accuracy. I reproduced the four-star sweep and **20 fractional-bit minimum**, but not those stronger claims.

5. **AMS thresholds reproduce; equal-precision comparison remains unproved.** I reran all five seeded `10⁻⁷` replicates and the direct-MC validation. The **0.29948 s at `10⁻⁹` is extrapolated by 9/7**, despite its “measured” field name. Gaussian-invariant pCN does not establish adequate conditional mixing or 20% relative probability error. Nested eccentric QAE also addresses a different statistic from the measured circular AMS calculation.

6. **P3 registered specificity fails decisively.** From stored per-star values:
   - M3−M1 >5: **16/17 Miras, 12/12 Cepheids**.
   - Exploratory M3−M2 >5: **15/17 Miras, 1/12 Cepheids**.
   - M3−M2 AUC **0.9362745** reproduces.
   - Its quoted `p=4.45×10⁻⁵` is **one-sided**; two-sided Mann–Whitney is **8.8974×10⁻⁵**.
   - The chromaticity comparison likewise has two-sided **p=0.002087**, twice the quoted value.

   Raw processing yields 2,328 matched transits across 30 stars, but the `<25`-transit filter excludes one 21-transit star: **actual CV analysis is 29 stars and 2,307 transits**. Two in-memory reruns produced some per-star LPD differences, up to **12.3647**, while preserving both threshold counts and AUC. Exact numerical reproducibility therefore remains unresolved.

7. **Tuna Z-drift is an unverified post-hoc hypothesis.** The result JSON contains no fitted model or uncertainty supporting `+95.6°/CCZ`. The quoted job-04 prediction misses observation by approximately **3.63 observed-binomial SEs**. The claimed SSE, 0.00554, is about **26.7×** the approximate shot-noise SSE scale. This is not a validated physical diagnosis.

8. **Additional scope issues:** the BFS establishes an eight-CZ optimum within its searched parity-network construction, not all possible circuit families. Integer `round(7S/Smax) >= 6` corresponds approximately to `S/Smax >= 5.5/7`, not a literal continuous `6/7` cutoff. P1’s ±5.97 reproduces analytically for the implemented quadratic objective, but encodes an L2 systematic bound; it is not the worst case for independently bounded `|δᵢ|≤6.1` systematics. Under that box interpretation, the same weights give approximately **7.96 μas** RMS.

P2’s published summary is partly hard-coded from an earlier log. Its arithmetic is consistent, but I did not independently rerun all injections or recover their paired outcome arrays. The +8.7 pp period-recovery result cannot replace the registered detection-recall endpoint.

Include these caveats **verbatim** in the final report:

> “The Grover and QAE DEAD-END classifications apply to the stated workload, resource estimates, classical baselines, and runtime assumptions. They are not universal impossibility results.”

> “The preregistration specifies Toffoli/s, whereas the reported crossover table uses T/s. The reported 7.37-fold CPU slowdown requires the T/s convention; the registered 10-fold advantage criterion still fails under the optimistic compute-only Toffoli/s interpretation.”

> “The executed H2-1E experiment used eight templates per instance instead of the sixteen specified in the lock and consumed 42.75 eHQCs against a registered cap of 40.0. These are protocol deviations; the original G5 protocol was not satisfied.”

> “H2-1E is an emulator, not a physical QPU. Scores were classically precomputed. H2-1E and Tuna-9 results establish restricted circuit-component behavior, not end-to-end Gaia computation or quantum speedup.”

> “The P3 preregistered comparison against Kepler fails the compact-control specificity criterion: 12 of 12 Cepheids exceed ΔLPD(M3−M1)>5. The M3−M2 discriminant is exploratory and requires a newly locked independent validation.”

> “P3 cross-validation analyzed 29 stars and 2,307 transits after excluding one 21-transit star. The quoted small Mann–Whitney p-values are one-sided, and exact per-star LPD reproducibility remains unresolved.”

> “The +95.6°/CCZ Tuna-9 Z-drift interpretation is a post-hoc, unverified model hypothesis. Neither the fitted angle nor coherent self-rephasing has been established as the physical cause.”

> “The 10⁻⁹ AMS runtime is extrapolated, not measured. Simulator-tail calibration does not establish real-Gaia instrumental false-alarm probabilities, and equal relative-error precision between AMS and QAE has not been demonstrated.”

> “Lean 4.16.0 checks eight theorems with zero sorry and zero custom axioms; four are axiom-free and four use standard logical axioms. These proofs do not certify the full oracle, the Long hardware implementation, or physical runtime.”

Thus, **commit the two qualified `DEAD-END` entries and only provisional development-review entries for hardware diagnostics and P3**. Do not retain the current blanket gate-pass language.
