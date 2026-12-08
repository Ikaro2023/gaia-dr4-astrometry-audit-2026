# Blind kill-test of Methods #1–#3 for Gaia DR4

I made no tool calls and read no files. Every number below comes from first-principles estimates. Anything that depends on your archived data is written as a conditional and turned into a test you can run.

---

## Bottom line

| Method | Verdict | What kills it | What survives |
|---|---|---|---|
| **#1 Phase-compiled LCU/QSP** | **DEAD-END** as a quantum method. Only the classical NUFFT/Kapteyn condensation survives, and it is an engineering improvement, not a breakthrough. | Gaia measures one direction along the scan, so the detection statistic is a ratio of quadratic forms. That needs a 4×4 matrix inverse G(ω)⁻¹ that changes with frequency. LCU cannot do that without digitising amplitudes, which costs ~1/ε extra oracle calls. The quantum/classical crossover M\* is ≳10²⁰, while the real search grid is M ≲ 10⁷. | A NUFFT-based multi-harmonic periodogram for 1D (along-scan) astrometry, using Kapteyn/Bessel-series orbits |
| **#2 AC-SQD** | **DEAD-END** for every species you named. The "AC" coupling is a category error. | Every species is classically tractable, or the electronic-structure method is not what limits the result. SQD has no proven speedup and only works where classical selected CI also works. | A complex-Hermitian SQD pipeline check. It validates code and is not a science result. |
| **#3 AstroQEC Hodge/L1** | **CLASSICAL DIAGNOSTIC, not a breakthrough.** It is GLS plus robust regression, and the Hodge framing is prior art (HodgeRank, 2011). | The gradient part is exactly GLS. Cycle tests are anchor-free, but so are GLS residuals. Biases that act on a whole node are invisible to it. Its effective code distance equals the graph's edge connectivity λ(G), which is probably below 3 here. | The identifiability check (λ(G), leverages, bridges) and L1 recovery of two or more corrupted edges. The 110D ap_xp QTDA idea is **DEAD**. |

---

# Method #1: Phase-compiled LCU/QSP

## 1A. True Clifford+T cost

**Setup.** n = 64 transits (6 index qubits), q = 30 frequency qubits, and ε per rotation set by the total error budget.

Total rotation count:
- Rotations per call: N_rot ≈ 2nq ≈ 3,840. Each controlled-RZ costs 2 RZ, and unary iteration over n adds only 4n − 4 ≈ 252 T (Babbush et al. 2018).
- Oracle calls: d_QSP × √M × Dürr–Høyer factor ≈ 10² × 10³ × 10 ≈ 10⁶.
- Total rotations ≈ 4×10⁹. With a total error budget of 10⁻³, that gives ε ≈ 2.5×10⁻¹³, so log₂(1/ε) ≈ 42.

Ross–Selinger synthesis costs ≈ 3·log₂(1/ε) ≈ 126 T per RZ.

| Cost item | T-count |
|---|---|
| Raw phase oracle, synthesised RZ | 3,840 × 126 ≈ **4.8×10⁵ T** |
| Raw phase oracle, cheapest version: look up θ_i = Δω·t_i in a QROM (b = 40 bits), then do q controlled shift-adds into a phase-gradient register | 4n + 4qb ≈ 256 + 4,800 ≈ **5×10³ T** |

The cheapest version is a multiplier: a q×b schoolbook multiply-accumulate. Calling the method "multiplier-free" makes it more expensive. The 21.6M figure came from Halley/Kepler transcendental functions, not from the linear phase ωt.

**The α penalty.** The block-encoding gives the amplitude a = F(ω)/‖y‖₁.
- For Gaussian residuals, α = ‖y‖₁/‖y‖₂ ≈ √(2n/π) ≈ 6.4 when n = 64 (the upper bound is √n = 8).
- The power statistic P = |F|²/‖y‖₂² follows Exp(1) under noise. A false-alarm probability of 10⁻⁷ across 10⁶ trials needs P ≳ 30, so a²_threshold = P/α² ≈ 0.73.
- Telling P = 30 apart from P = 25 is an amplitude gap Δa ≈ 0.07.
- The QSVT threshold polynomial therefore needs degree d ≈ (1/Δa)·ln(1/δ) ≈ 14 × 9 ≈ **10² oracle calls per marking**.

**Eccentric orbits.** The Kapteyn/Bessel series J_h(he) converges geometrically. The per-harmonic ratio is ρ(e) = e·exp(√(1−e²)) / (1+√(1−e²)).

| e | ρ | Harmonics H for 10⁻³ truncation |
|---|---|---|
| 0.3 | 0.40 | 8 (ρ⁸ = 6×10⁻⁴) ✔ |
| 0.5 | 0.64 | ~15 |
| 0.8 | 0.91 | ~74 |
| 0.9 | 0.97 | ~220 |

**H ≈ 8 is valid only for e ≲ 0.3.**

**The fatal problem (see 1B).** The Gaia statistic is not |F|². It is the profile χ² with the 4 Thiele–Innes amplitudes eliminated: Δχ²(ω) = bᵀ G(ω)⁻¹ b. That needs about 2H complex sums for b plus O(H²) sums for G, digitised by coherent amplitude estimation at precision ε_A ≈ 10⁻³, which costs ~π/(2ε_A) ≈ 1.6×10³ calls per sum.

| Oracle variant | T per *marking* call | vs 21.6M Kepler |
|---|---|---|
| Toy \|F\|² + QSP, synthesised RZ | 10² × 4.8×10⁵ ≈ 4.8×10⁷ | **2.2× worse** |
| Toy \|F\|² + QSP, phase gradient | 10² × 7×10³ ≈ 7×10⁵ | 30× better (but the statistic is wrong for Gaia) |
| Correct 1D profile χ², circular orbit (H = 1, ~11 sums) | 11 × 1.6×10³ × 7×10³ ≈ 1.2×10⁸ | **~6× worse** |
| Correct 1D profile χ², eccentric orbit (H = 8, ~124 sums) | ≈ 1.4×10⁹ | **~65× worse** |

**Answer to 1A:** the method beats Kepler only for the wrong statistic. For the correct Gaia statistic it is 6–65× worse. Either way, both quantum versions lose to classical computing by ≥10⁹ (see 1C).

## 1B. Q_b projection and the G⁻¹ inverse

The along-scan model is w_i = Σ_c θ_c B_c(t_i), with θ = (A, B, F, G) and basis functions {cosψ_i·X_i, sinψ_i·X_i, cosψ_i·Y_i, sinψ_i·Y_i}.

- **Q_b (the 5-parameter single-star projector) does not depend on ω.** Pre-whitening it into the data is fine, because b(ω) = Bᵀ W Q_b y. Diagonal σ_i weighting folds into the amplitudes at no cost.
- **G(ω) = Bᵀ W Q_b B = G₀(ω) − C(ω)ᵀ (AᵀWA)⁻¹ C(ω)** depends on ω, is not diagonal, and every entry is another Fourier sum at frequencies 0, ω and 2ω. The Schur complement correctly handles the rank-5 Q_b correction. It **cannot remove the ω-dependent 4×4 inverse.**
- The Lomb–Scargle-style shortcut G ≈ (n/2)I fails exactly at the scan-law aliases (63-day precession, 6-hour spin, 1 year). That is where Gaia's false positives come from. The condition number κ(G) blows up there, which also blows up any QSVT inverse, whose degree scales as O(κ·log 1/ε).

**Verdict for 1B:** the clean LCU factorisation is broken.

## 1C. Crossover against classical computing

- **Classical cost per template:** n·H·10 flops / 10¹³ flops/s ≈ 5×10⁻¹⁰ s on a GPU. With NUFFT across frequencies, the amortised cost per template drops to O(log M), which is even lower.
- **Quantum cost per call:** at least 10⁶–10⁹ T × 1 µs per logical T (an optimistic rate) ≈ 1–10³ s.
- **Crossover:** M\* = (C_q/C_c)² ≈ (2 s / 5×10⁻¹⁰ s)² ≈ **10¹⁹–10²⁵**.

The physical grid is far smaller: about 10³ periods × 30 eccentricities × 50 periastron times ≈ 10⁶ templates per star. That is also roughly the number of independent templates 64 data points can resolve.

Wall-clock at M = 10⁶:

| | Time per star |
|---|---|
| Classical | ~0.5 ms |
| Quantum | ~10³ (√M) × 10 (Dürr–Høyer) × ≥2 s ≈ **≥10⁴ s** |
| Quantum loses by | ≥10⁷–10⁹× |

**VSH gravitational-wave case.** Condensing ~10¹¹ along-scan observations onto L ≤ 64 VSH coefficients costs O(N·L) ≈ 10¹³ flops. It is classical, takes about a second, and does all the useful work. After that, the F-statistic analytically removes 4 amplitude parameters. The remaining search is about 10³–10⁵ frequencies × 10²–10⁴ sky patches, which takes ≈ 0.1 s on a GPU.

The general rule: **once the input is condensed enough to load into a quantum computer, the problem is small enough to solve classically.** The remaining parameter space is low-dimensional and polynomial in size, so there is no exponential search for Grover to speed up.

I am not making claims about the internals of arXiv:2506.19206; I have not checked them blind.

**Verdict for #1: DEAD-END.** What survives is the classical Kapteyn-series + NUFFT 1D astrometric periodogram with exact G(ω), at O((n + M) log M) per star. Before calling it new, check it against the Gaia DR3 NSS pipeline and The Joker (Price-Whelan 2017).

### Gates for Method #1

| ID | Test | Pre-registered pass/fail |
|---|---|---|
| G1.1 | Find the smallest H(e) with along-scan model error below 0.1σ_w on your real orbit set | Prediction: H ≤ 8 only for e ≤ 0.30. Report the fraction of the catalogue with e > 0.3. If it is > 20%, the claim "H ≈ 8" is **falsified**. |
| G1.2 | On real epoch t_i and ψ_i, compute κ(G(ω)) across the grid and the error in Δχ² from G ≈ (n/2)I | **Factorisation killed** if median \|Δχ² error\| > 5% *or* > 1% of frequencies have κ > 100 |
| G1.3 | Qiskit Aer: 6 index qubits + q = 4–6 frequency qubits. Check ⟨0\|U\|0⟩ = F(ω_j)/‖y‖₁ | Error ≤ 10⁻⁸ for all j. Measured α on real residuals should be 6.4 ± 1. After gridsynth at ε = 10⁻¹⁰, T-count should be 2nq·(3·log₂(1/ε)) ± 25%. The phase-gradient build should come in at ≤ 4n + 4qb ± 25%. |
| G1.4 | Benchmark a classical NUFFT multi-harmonic periodogram against brute force | Agreement ≤ 10⁻⁶ relative, identical recovery of injected orbits, < 10 ms per star on CPU at M = 10⁶ |
| G1.5 | Compute M\* = (C_q/C_c)² from *measured* C_c and C_q (at 1 µs per T) | Quantum is viable only if M\* < 10⁸. **Prediction: M\* ≥ 10¹⁹ → DEAD.** |

---

# Method #2: AC-SQD

## The "AC" coupling is a category error

The astrometric mass M does not appear in any molecular or atomic Hamiltonian. It reaches the spectrum only through the chain M → log g → atmospheric pressure → perturber density → line broadening and shifts. That is a prior on the atmosphere fit, not a constraint on the diagonalisation.

How strong is that prior? For white dwarfs, R ∝ M^(−1/3) roughly, so g ∝ M^(5/3) and σ(log g) ≈ (5/3) × 0.434 × σ_M/M.

- Example: LAWD 37's astrometric-microlensing mass (McGill et al. 2023) is about 0.56 ± 0.08 M☉.
- That gives σ(log g) ≈ 0.10 dex.
- Spectroscopic log g is typically ±0.05–0.1 dex, so this is **not a "hard boundary condition."**

## 2A. Which species are classically trivial and which are hard

The atomic unit of magnetic field is B₀ = 2.35×10⁵ T = 2,350 MG, so **10–500 MG is 0.004–0.2 a.u.** That is the intermediate regime, not the extreme one.

| Species / problem | Electrons and orbitals | Status |
|---|---|---|
| H, He in B (magnetic DA/DB/DAP) | 1–2 e⁻ | **Classically exact.** 2D grids, Hylleraas, and finite-element methods; field-dependent tables already exist. |
| C, Li, Be atoms in B | ≤ 6 e⁻ | **Classical.** Finite-field HF and CCSD(T) with complex orbitals (Stopkowicz, Gauss, Teale, Helgaker and co-workers). With the atom at the gauge origin, the London phase is trivial. |
| C₂ in 100 MG (Swan bands, DQ) | 12e, minimal CAS (8e,8o); cc-pVDZ full CI (12e,28o) is done classically by SHCI/FCIQMC | **Classical.** A complex field costs about 4× and lowers the symmetry. That is still well within CASSCF/MRCI reach. The DQ problem is pressure distortion of the bands in a dense He fluid (atmosphere physics), not correlation energy. |
| Ca/Mg/Fe–He pressure shifts (van Maanen 2) | Diatomic X–He potential curves; Fe–He is the hardest (open 3d) | **Classical.** MRCI/CCSD(T) curves plus line-shape theory. The hard part is the many-body dense fluid, which is DFT-MD territory. |
| TiO / VO / ZrO with spin-orbit | 2–4 open d electrons, CAS ≈ (10–14e, 12–16o); DMRG handles 40–80 orbitals with bond dimension ~10³ | **Classical.** ExoMol line lists for these molecules are limited by basis-set incompleteness and ~100 cm⁻¹ errors in excited-state band origins, which are fixed empirically with lab data. Spectroscopic accuracy (~10 cm⁻¹ ≈ 0.05 mHa) is 30× tighter than chemical accuracy. QPE would need ~10¹⁰–10¹¹ Toffolis per state per geometry, times ~10³ states × geometries. **No quantum route beats empirical correction against lab data.** |
| C/O core crystallisation EOS | Degenerate electrons at r_s ~ 0.01 | **Classical, and weakly correlated.** Dense electrons behave almost like an ideal Fermi gas. Ions are handled by classical Monte Carlo (OCP/TCP). |
| Warm dense matter with θ = T/T_F ~ 1, r_s ~ 1–5 | Extended, finite-temperature | **The only real classical wall here** (the fermion sign problem in path-integral Monte Carlo). Quantum cost is ≳10¹³ Toffolis (first-quantised stopping-power estimates). FTQC only, 2035+, and not needed for WD atmospheres: dense He at 10⁴ K has θ ≈ 0.05, where DFT-MD works. |

**Where classical methods genuinely fail:** strong correlation across roughly 50 or more entangled orbitals in a structure that is not quasi-1D (multi-metal clusters such as FeMoco), or the warm-dense sign-problem regime. **None of your tracks are in either regime.**

**About Mira XP calibration:** the Mira problem (BP−RP = 4–7) comes from colours outside the calibrated ν_eff range, variability, and photocentre wobble from convection. The accuracy of TiO opacities is not what limits it.

## 2B. Physics and SQD traps

**(i) Complex Hamiltonians and London orbitals.**
- SQD samples bitstrings on the quantum device and diagonalises classically, and a classical complex Davidson solver handles a Hermitian matrix without trouble.
- Traps:
  - **Molecules need London/GIAO orbitals,** or you must quantify the dependence on gauge origin. This error grows with B times the distance from the origin, and at 0.2 a.u. it is not negligible for C₂.
  - **Field orientation** relative to the molecular axis breaks the axial symmetry, so you need orientation averaging.
  - **Spin-orbit coupling breaks S_z conservation.** Standard SQD assumes fixed N_α and N_β (an α×β product subspace). With SOC you need generalised spin-orbital bitstrings: twice the qubits and no product-subspace trick.
  - **Verify** whether the selected-CI kernel in your SQD stack accepts complex integrals. I believe the common PySCF-based path assumes real integrals, but check that before relying on it.

**(ii) No proven speedup.**
- SQD is a heuristic. It works only if the ground state is concentrated on poly(n) determinants. When that holds, classical selected CI (HCI, CIPSI, ASCI) finds those determinants too.
- Sampling from the true ground state is an inefficient way to choose determinants; see Reinholdt et al., JCTC 2025, on the limits of quantum-selected CI.
- Published large-scale SQD energies (for example the 77-qubit N₂ and Fe–S runs) were worse than SHCI and DMRG.
- Krylov-SQD's guarantees are conditional on sparsity.
- **Even QPE's "exponential speedup" depends on a good initial-state overlap.** Lee et al. (Nat. Commun. 2023) found no evidence of generic exponential quantum advantage in ground-state chemistry.

**(iii) An honest pilot.**
- At 8–12 qubits (4–6 spatial orbitals), the full CI space has 36–400 determinants. A few hundred shots sample all of it, so **SQD is exact by construction and the test is uninformative.**
- The only non-trivial algorithmic test uses 20–28 qubits on an emulator, with the subspace kept to ≤ 5% of the full CI dimension, compared against classical selected CI **at the same dimension**.

### Gates for Method #2

| ID | Test | Pass/fail |
|---|---|---|
| G2.1 | Classical triage for each species: grow the active space with CASSCF → NEVPT2/MRCI and DMRG (bond dimension ≤ 4000) | Call a species "quantum-hard" only if DMRG fails to converge to 1 mHa at the active space needed to converge the observable. **Prediction: C₂, TiO, VO, ZrO, and Ca/Mg/Fe–He all classical.** |
| G2.2 | Sensitivity: shift TiO band origins by ±100 cm⁻¹ and propagate to band-integrated BP/RP flux | **2B is killed** if Δflux < XP calibration residual for Miras |
| G2.3 | Mass prior: compute σ(log g) from each astrometric mass | AC is **killed** if σ(log g)_astrometric ≥ σ(log g)_spectroscopic. Prediction: ≈ 0.10 dex vs 0.05–0.10 dex. |
| G2.4 | Correctness pilot (12 qubits): C atom or CH⁺ with (6e,6o) at B ∈ {0, 0.01, 0.05, 0.1, 0.2} a.u.; Hartree–Fock vs full CI vs complex SQD | \|E_SQD − E_FCI\| ≤ 1 µHa; reproduce the singlet–triplet crossing field B_c within 10⁻³ a.u.; gauge-origin shift test: drift ≤ 10 µHa or reported. **Claim code validation only.** |
| G2.5 | Algorithmic test (20–28 qubits, emulator): energy error at subspace fraction f ∈ {1%, 5%} vs HCI at equal dimension | SQD passes only if its error is ≤ HCI's. **Prediction: FAIL.** |

---

# Method #3: AstroQEC

## The real graph structure

A measurement here is ϖ_obs(population p, cell c) = ϖ_true(p) + Z(c). That makes the network a **bipartite graph** between populations and cells, not a set of cell-to-cell bridges.
- QSOs act as ground (ϖ_true = 0).
- LMC, SMC, and each globular cluster carry their own unknown parallax as a node, unless anchored externally with a finite uncertainty.

So **β₁ = |E| − |V| + (number of components).** Any cell observed by only one population is a dangling leaf and is untestable.

## 3A. Identifiability: the code distance is the edge connectivity

Write the check matrix as H = Cᵀ (cycles × edges). Then H·b = 0 exactly when b is a gradient (b ∈ im d₀, the cut space), so the sparsest invisible error is the smallest edge cut. Therefore **spark(H) = λ(G), the edge connectivity**, and that is the effective code distance:

- **Detecting** a bias on edge e requires that e is not a bridge. Equivalently its leverage h_e = w_e·R_eff(u,v) < 1. A bridge always has residual exactly 0.
- **Localising one bad edge** requires λ ≥ 3, with no 2-edge cuts. Edges in series share identical syndrome columns.
- **Recovering k bad edges (ℓ₀)** requires λ > 2k.
- **ℓ₁ recovery** requires the weighted cut condition: for every cut, the weight of corrupted edges in that cut is below half the cut's total weight. This is a null-space property you can check directly.

**The biggest trap: a bias on a whole node is pure gauge.** A bias that belongs to an entire population (crowding, colour, or magnitude terms in the LMC or a GC) is a gradient. **It produces exactly zero holonomy.**

The Z2 statistic (8-New-GC − LMC-New) is already a single loop through the external distance anchors. **One loop cannot localise anything,** because every edge in it has the same syndrome.

**Smallest working design: K₃,₃.** Three populations, each measured in the same three cells, with all 9 edges present. Then λ = 3 and β₁ = 9 − 6 + 1 = 4.
- Leverage per edge: h_e = 5/9.
- Studentised residual of the biased edge: t = (1−h)·b / (σ√(1−h)) = (2/3)·(b/σ).
- At b = 6 µas and σ_e ≈ 1.6–2.3 µas: t ≈ 1.7–2.5, so the right edge wins only **~40–55%** of the time among 9 candidates.
- **≥ 90% correct localisation needs t ≳ 4, i.e. b/σ_e ≳ 6, i.e. σ_e ≲ 1 µas.**

Whether your 130k stars can populate a 3-edge-connected core is unclear. The reference populations barely overlap in (G, colour, hemisphere): QSOs are faint and blue, Cepheids and eclipsing binaries are bright, and the LMC is only in the south. The prior expectation is λ ≤ 2 for most of the graph.

**Statistics warning about Z2 itself.**
- Gaia parallaxes have spatially correlated systematics on scales below a degree. In DR3 this was about 10 µas; DR4 is unknown and must be measured from the covariance of QSO pairs, V(θ).
- If the ±2.29 µas does not include this floor, add it. A floor of ~3 µas for the GC average and ~2 µas for the LMC gives σ ≈ 4.3 µas, and Z2 drops to about **1.4σ**.
- The combined P8+P9 3.13σ also needs a trials factor for however many gates were examined.

**Fix the topology mislabel.** The celestial sphere has β₁ = 0: there are no non-contractible loops on the sky. Your "harmonic" mode is only a cycle you chose not to fill with a 2-cell. Model scan-law patterns as a smooth field on the sky, for example in VSH.

## 3B. What Hodge + L1 adds over GLS

- **d₀φ is the GLS estimate.** The Hodge Laplacian L₀ = d₀ᵀWd₀ is the GLS normal matrix. Identical.
- **Gauge invariance gains nothing.** GLS residuals (I − H)A, and any contrast cᵀφ with c ⊥ 1, are already independent of the anchor.
- **The curl/harmonic split carries no information from the data.** It depends entirely on which cycles you declare as faces; fill every fundamental cycle and h = 0. At most it gives a χ² split into orthogonal per-loop pieces, which is standard.
- **For one bad edge, the answer is identical to standard regression diagnostics.** Under the mean-shift outlier model, the maximum-likelihood bad edge is argmax_e r_e² / (σ_e²(1 − h_e)): the largest studentised residual, i.e. Cook's distance or leave-one-out. **Same decisions.**
- **The real gain is for two or more bad edges.** L1/IRLS (least absolute deviation) avoids the masking and swamping that L2 suffers, and gives exact recovery under the cut condition above.
- **The MWPM analogy is wrong for real-valued biases.** MWPM decodes binary errors on graph-like codes. The correct tool is LAD regression.
- **Prior art:** Jiang, Lim, Yao & Ye (2011), "Statistical ranking and combinatorial Hodge theory" (HodgeRank), and later robust ℓ₁/LASSO-HodgeRank outlier detection. Cite it; do not claim it as new.

## 3C. QTDA on the 110D ap_xp spectra

**DEAD.**
- QTDA estimates *normalised* Betti numbers β_k / |S_k| to additive error. Real astrophysical features are a handful of cycles inside a huge complex, so they need exponentially fine precision.
- Berry et al. (PRX Quantum 2024) find superpolynomial advantage only in contrived cases, and at best quadratic to quartic otherwise.
- Loading the input also kills it: every pairwise distance in 110D gets computed classically anyway.
- Classical persistent homology (Ripser) on a 10⁴–10⁵ subsample after PCA does the job.

### Gates for Method #3

| ID | Test | Pass/fail |
|---|---|---|
| G3.1 | Build the real bipartite graph and compute λ(G), β₁, all leverages h_e, and the bridges (h_e = 1) | Localisation claims are allowed **only** for edges inside 3-edge-connected components. Prediction: most of the graph has λ ≤ 2. |
| G3.2 | Equivalence check: Hodge d₀φ vs GLS φ̂; cycle projection vs GLS residual | Agreement ≤ 10⁻¹² (expected to be exact) |
| G3.3 | Monte Carlo: inject single biases b ∈ {2, 4, 6, 8, 10} µas on each edge, using real σ_e plus the V(θ) floor | Pass only if P(correct edge) ≥ 0.9 at b = 6 µas. **Prediction: fail unless σ_e ≤ 1 µas.** |
| G3.4 | Recompute Z2 with the angular-covariance floor from QSO pairs and a trials factor | Report the new significance. If it is < 2.5σ, the Z2 "failure" goes to statistical review, not physics. |
| G3.5 | Inject two bad edges: compare L1 vs L2 (max studentised residual) and check the cut condition numerically | L1 must beat L2 in recovery rate by ≥ 20 points wherever λ ≥ 5; otherwise drop the "QEC decoder" framing |
| G3.6 | Lean 4.16.0: prove d₁∘d₀ = 0 for your incidence matrices, plus a finite certificate that for every edge pair e ≠ e′ there is a cycle containing e but not e′ (that is the λ ≥ 3 condition). Also prove ‖y‖₁ ≤ √n‖y‖₂ for the α bound in Method #1. | All proofs compile. If you use `native_decide`, list it as a trust assumption. Lean checks the combinatorics, not the astrophysics. |
| G3.7 | QTDA kill check: Ripser on a 10⁴ subsample of PCA-reduced ap_xp | If no H₁ feature lives longer than the 99th percentile of a bootstrap null, QTDA is formally dead (it is already dead on complexity grounds) |

---

## Final ranking

1. **What to run today:** G3.1 and G3.4. They take minutes and may reclassify your Z2 failure from a physics anomaly to an unidentifiable gauge mode or an understated error bar. That is the result with the highest stakes.
2. **Worth running:** G1.2 and G1.4. They can deliver a real classical improvement (an exact-G NUFFT periodogram for 1D astrometry) and formally retire the quantum Method #1.
3. **Run only as a software-correctness exercise:** G2.4. Do not attach any science or advantage claims to it.
4. **Kill on paper now:** the "AC" mass coupling, the 110D QTDA idea, and the claim that a "multiplier-free" design is cheaper.

Pre-register every threshold above, with its commit hash, **before** looking at the outputs.
