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