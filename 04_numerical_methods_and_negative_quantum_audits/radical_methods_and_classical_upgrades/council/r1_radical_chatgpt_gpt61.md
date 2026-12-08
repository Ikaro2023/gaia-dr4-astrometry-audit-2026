**None of the three constructions currently establishes a quantum advantage on your Gaia archive.** Method #1 removes expensive arithmetic but leaves an expensive coherent search over a classically structured Fourier problem. Method #2 has a legitimate quantum-chemistry target, but neither the astrometric coupling nor SQD supplies a speedup theorem. Method #3 has the clearest useful application today—and its mathematics is classical robust network estimation.

I did not read `council/` or inspect project results. Your archive counts, timings and Z2 significances are treated as supplied evidence, not independently verified measurements. The gates below are proposed preregistrations, not reported results. I cannot write the requested diary in this read-only session.

| Method | Verdict under your requested taxonomy | What survives |
|---|---|---|
| #1 | **DEAD-END** for a demonstrated Gaia quantum breakthrough | Classical harmonic condensation; a cheaper FTQC phase primitive |
| #2 | **FTQC-ONLY SURVIVOR**, conditional on demonstrating a genuinely hard chemistry instance | Correlated magnetic/multistate chemistry; SQD remains heuristic |
| #3 | **CLASSICAL BREAKTHROUGH (Q-INSPIRED ONLY)** as a research direction | Robust cycle diagnostics, provided the bridges contain independent information |

“Breakthrough” in the last label is **not an established result**. Hodge decomposition and sparse-error correction are existing mathematics; the potentially valuable contribution is their validated application to this calibration network.

---

**1A. The phase primitive is cheaper; the threshold oracle need not be.**

Your circuit is plausible, but three advertised simplifications need correction:

1. Generic controlled rotations still require synthesis.
2. Forming a power is not implementing a sharp threshold.
3. \(\alpha\) depends on the specified block encoding and signal normalization; it is not an extra universal penalty to multiply into every construction.

Define
\[
F_j=\sum_i y_i e^{i\omega_jt_i},\qquad S=\|y\|_1.
\]
With
\[
P|0\rangle=\sum_i\sqrt{|y_i|/S}|i\rangle,
\]
and a diagonal unitary containing both the Fourier phase and the sign/phase of \(y_i\),
\[
\langle0|P^\dagger D_jP|0\rangle=F_j/S.
\]

Thus, **your prepared state without the signs computes the wrong statistic**. Also,
\[
\alpha=S/\|y\|_2\in[1,8]
\]
for \(n=64\), but this is specifically the conversion between \(F/S\) and \(F/\|y\|_2\). It is not necessarily the normalization of a different construction based on a uniform-state overlap.

For the requested implementation, let \(N_R=2nq\): a straightforward controlled-\(R_Z\) decomposition uses two synthesized single-qubit rotations. Unary selection contributes \(O(n)\) Toffoli-type operations when shared across frequency bits; state preparation adds further rotations. It need not cost \(O(nq)\) separate equality computations.

Using the typical Ross–Selinger leading term,
\[
T_R\simeq3\log_2(1/\epsilon_R),
\]
the following is an **optimistic rotation-only budget**, allocating \(10^{-3}\) error across one degree-\(d\) marked oracle:
\[
T_{\rm mark}\approx
3dN_R\log_2\!\left(\frac{dN_R}{10^{-3}}\right).
\]
The synthesis formula has additional lower-order terms; it is not an exact compiled count. [Ross–Selinger](https://arxiv.org/abs/1403.2975)

| \(q\) | \(d\) | Rotation-only \(T_{\rm mark}\) | Versus 21.6M T |
|---:|---:|---:|---:|
| 20 | 8 | 1.49M | 14.5× cheaper |
| 40 | 8 | 3.11M | 6.95× cheaper |
| 20 | 80 | 16.96M | 1.27× cheaper |
| 40 | 80 | 35.16M | 1.63× more expensive |
| 20 | 800 | 190M | 8.80× more expensive |
| 40 | 800 | 392M | 18.2× more expensive |

These exclude state preparation, QSP phase synthesis, reflections, scan-angle channels, Gram-matrix handling and possible constant factors from constructing the power block.

For an amplitude threshold separated by a promised gap \(\Delta\) in \(F/\|y\|_2\), the conventional approximation scaling is
\[
d=O\!\left(\frac{\alpha}{\Delta}\log\frac1\eta\right),
\]
where \(\eta\) is threshold approximation error. A degree-2 polynomial can form a quadratic quantity; **it cannot resolve an arbitrarily sharp threshold**. [QSVT framework](https://arxiv.org/abs/1806.01838)

At \(\alpha=8\), even the optimistic scale \(\alpha/\Delta\), **before the logarithmic accuracy factor**, gives \(d=80\) for \(\Delta=0.1\), or \(800\) for \(\Delta=0.01\).

If you first block-encode normalized power,
\[
|F|^2/S^2=\frac{|F|^2/\|y\|_2^2}{\alpha^2},
\]
a gap specified in the unscaled power shrinks by \(\alpha^2\). You cannot automatically reuse the amplitude-gap formula.

Nor should you multiply by another \(\alpha\) after already including normalization in \(d\). That would double-count the same issue.

There is an additional end-to-end precision cost. For one marked item, Grover uses approximately
\[
K=\frac\pi4\sqrt M.
\]
Allocating total synthesis error \(0.01\) across the entire search raises the \(d=80\) rotation-only figures to approximately:

- \(q=20\): **20.9M T per marked-oracle application**;
- \(q=40\): **55.2M T per application**.

**Blunt answer:** yes, the raw phase circuit can beat 21.6M T. No, the supplied information does not establish that the complete threshold oracle does. A “true factor” requires a threshold gap, a complete statistic, a compiled circuit and an end-to-end error budget.

---

**1B. Baseline projection preserves some structure; diagonal whitening does not solve the whole problem.**

Let \(W=\Sigma^{-1}\), \(B\) contain baseline columns, and \(A(\omega)\) contain the four along-scan orbital columns. Define
\[
R_B=I-B(B^\top WB)^{-1}B^\top W.
\]
The profiled improvement is
\[
\Delta\chi^2(\omega)=v^\top G^{-1}v,
\]
where
\[
v=A^\top WR_By,\qquad
G=A^\top WR_BA.
\]

The distinction is decisive:

- \(R_By\) can be computed once.
- Elements of \(v\) retain harmonic-transform structure, with scan-angle weights.
- **\(G\) is generally frequency-dependent and non-diagonal.**
- Its inverse, or a certified approximation to it, remains part of the statistic.

For diagonal \(W\), Schur complements express these quantities through a finite collection of weighted harmonic sums. This preserves substantial classical Fourier structure and potentially quantum phase structure. It does **not** make one \(|F|^2\) equivalent to the orbital likelihood.

For dense temporal covariance, whitening generally mixes epochs. You then need a structured covariance treatment, extra block encodings, or many more sums. “Diagonal pre-whitening” is not a solution to dense correlated noise.

Conditioning is another wall. For a relative perturbation \(\epsilon_G\), inversion sensitivity scales roughly as
\[
\kappa(G)\epsilon_G,
\]
when this quantity is small. If \(\kappa(G)=10^6\), percent-level control can require \(\epsilon_G\lesssim10^{-8}\). Near baseline degeneracies, a rank-revealing formulation is essential.

**Survivor:** harmonic representations of the sufficient sums.  
**Killed:** treating one Fourier power as the exact four-parameter profiled astrometric statistic.

---

**1C. There is no measured GPU crossover; the optimistic formula is already unfavorable.**

Against a classical linear scan with rate \(r_C\), and assuming one marked item,
\[
t_Q\simeq\frac{\pi T_{\rm mark}}{4R_T}\sqrt M,\qquad
t_C=M/r_C.
\]
Therefore,
\[
M^*=\left(\frac{\pi T_{\rm mark}r_C}{4R_T}\right)^2.
\]

Using your CPU rate \(r_C=433{,}689\,{\rm s}^{-1}\) and an illustrative \(T_{\rm mark}=20\)M:

| Effective logical T throughput \(R_T\) | Optimistic \(M^*\) |
|---:|---:|
| \(10^6\) T/s | \(4.64\times10^{13}\) |
| \(10^9\) T/s | \(4.64\times10^7\) |

These are hypothetical throughput assumptions, not hardware forecasts. Factory count, serial depth and logical-qubit resources remain unspecified.

At \(M=2^{20}\), that CPU scan takes **2.42 s**; the hypothetical quantum search at \(10^6\) T/s takes **4.47 hours**. At \(2^{40}\), the corresponding figures are **29.3 days** and **191 days**, before tighter precision requirements.

The more damaging comparison is against a structured classical algorithm:
\[
t_C\sim O(n+M\log M)
\]
for suitable NUFFT-based computations, rather than evaluating every template independently. A GPU crossover cannot honestly be given without measuring the actual Bessel/Gram/likelihood pipeline.

Two further kill-tests matter:

- **Eight harmonics are not uniformly adequate.** For large harmonic index,
  \[
  J_h(he)\sim \text{algebraic factor}\times e^{-h\rho(e)},\quad
  \rho(e)=\operatorname{acosh}(1/e)-\sqrt{1-e^2}.
  \]
  The exponential decay scales \(1/\rho\) are approximately **32 at \(e=0.9\)** and **1,055 at \(e=0.99\)**. These are not required truncation orders, but they destroy a universal \(H=8\) assumption.
- **Ten to 64 VSH coefficients are not automatically sufficient.** Ten E/B coefficients cover \(\ell=2\); 64 cover \(\ell=2,\ldots,5\). A directional coherent GW response need not lie entirely in that span. Masks, asynchronous sampling and correlated calibration errors complicate the projection.

The cited coherent-GW paper develops classical likelihood compression and discusses missing Gaia raw products; it does not establish your proposed VSH compression as lossless on this archive. [Wang et al.](https://arxiv.org/html/2506.19206v1)

**Verdict:** pursue classical condensation first. The quantum primitive survives as circuit engineering, not as a demonstrated Gaia breakthrough. Nothing here gives super-quadratic black-box search.

---

**2A. There is no exact electron-count boundary between classical and quantum difficulty.**

Failure depends on correlation, entanglement, basis, state count and required accuracy. CCSD(T) failure is not classical failure.

| Target | Honest assessment |
|---|---|
| H or H-like ions | One-electron problem; no many-body quantum advantage |
| He, He-like ions | Two-electron correlation is classically tractable with specialized methods; strong field complicates accuracy, not the basic complexity |
| Small-active-space C₂ | Multireference, but a classical benchmark |
| C₂ at 100 MG | A nontrivial magnetic chemistry problem; not established as beyond classical methods |
| Ca/Mg/Fe pressure shifts | Environmental interactions and thermodynamic sampling may dominate over isolated-atom diagonalization |
| TiO/VO/ZrO | Credible difficult **multistate spectroscopy** targets; no blanket classical impossibility |
| Warm dense C/O | Genuine many-body finite-temperature challenge; a molecular ground-state SQD calculation does not solve its EOS |

For scale, with \(N\) electrons in \(K\) spin orbitals, the unrestricted determinant count is \(\binom KN\):

| \(N,K\) | Determinants |
|---|---:|
| 6, 12 | 924 |
| 12, 24 | 2,704,156 |
| 20, 40 | \(1.38\times10^{11}\) |
| 40, 80 | \(1.08\times10^{23}\) |

These measure FCI size, **not DMRG/SHCI impossibility**. Forty to 80 *spatial* orbitals imply roughly **80–160 qubits** before reductions.

Classical FCIQMC calculations already address low-lying TiO/VO states. Your benchmark must include selected CI, DMRG and/or FCIQMC—not only HF and CCSD(T). [Transition-metal monoxide study](https://arxiv.org/pdf/2101.09873)

There is also a physical error in the proposed coupling:
\[
M_{\rm astrometry}
\longrightarrow g=GM/R^2
\longrightarrow P,T,\rho,\text{composition}
\longrightarrow H_{\rm embedded}.
\]
**Astrometric mass is not a hard boundary condition on an isolated electronic wavefunction.**

The published LAWD 37 microlensing mass is \(0.56\pm0.08\,M_\odot\): **14% relative uncertainty**, already about **0.062 dex in \(\log g\)** from mass alone if radius were fixed. Use its likelihood, not an exact mass constraint. Do not transfer that mass measurement to LAWD 96 without object-specific evidence. [McGill et al.](https://academic.oup.com/mnras/article/520/1/259/6880174)

---

**2B. Magnetic physics is real; an exponential SQD advantage is not established.**

Your field interval is
\[
10\!-\!500\,{\rm MG}=10^3\!-\!5\times10^4\,{\rm T}
=0.00425\!-\!0.213\ {\rm atomic\ units}.
\]
The orbital Zeeman scale \(\mu_BB\) is **0.0579–2.89 eV**. At the upper end, treating the field as a tiny spectral perturbation is untenable.

A minimal electronic Hamiltonian includes
\[
H(B)=H(0)+\frac B2L_z+BS_z+
\frac{B^2}{8}\sum_i(x_i^2+y_i^2),
\]
in atomic units, plus the required relativistic and environmental terms.

Finite-basis molecular calculations require gauge-origin control, typically through London/GIAO orbitals and complex integrals. This is established classical methodology, including complex coupled-cluster implementations. [Stopkowicz et al.](https://arxiv.org/abs/1505.08045)

**Complex SQD does not inherently break.** Sampling selects determinants; the classical projected matrix can retain complex entries and have complex eigenvectors.

What breaks is:

- discarding imaginary integrals;
- using a solver that silently assumes real orbitals;
- projecting onto an invalid symmetry sector;
- restricting sampling so severely that essential determinants never appear.

For example, for
\[
H=\sigma_y,
\]
every real state has expectation zero, whereas \(E_0=-1\). Yet sampling both computational basis states and diagonalizing the **complex** projected matrix recovers the answer exactly. Real sampling amplitudes do not, by themselves, imply real projected eigenvectors. The general Qiskit qubit SQD route supports projected complex matrix elements; the chemistry-specific path needs separate validation. [SQD API](https://qiskit.github.io/qiskit-addon-sqd/apidocs/qiskit_addon_sqd.qubit.html)

With spin–orbit coupling, generally conserve **total electron number**, not separate \(N_\alpha,N_\beta\).

**SQD has no general proven exponential speedup.** If the important determinant probability is distributed nearly uniformly over \(D\) configurations, obtaining substantial support takes \(O(D)\) samples. Strong determinant sparsity helps SQD—and may also help classical selected CI. The original SQD work establishes a hybrid computational approach, not a generic complexity separation. [SQD paper](https://arxiv.org/abs/2405.05068)

**QPE also does not have an unconditional exponential advantage for arbitrary chemistry.** It estimates energies efficiently given suitable Hamiltonian simulation and sufficient input overlap. With overlap \(\gamma\), unamplified successful ground-state sampling costs \(O(\gamma^{-2})\); preparing that overlap can itself be hard.

The opacity problem adds another wall:
\[
\kappa_\nu\propto
\sum_{a,b}p_a(T)|\langle a|\mu|b\rangle|^2
\,\mathcal L(\nu-\nu_{ba}).
\]
You need excited states, transition moments, thermal populations and line profiles—not one scalar ground-state energy.

At \(T=3000\) K,
\[
k_BT=0.259\,{\rm eV}\approx2085\,{\rm cm}^{-1}.
\]
Multiple low-lying electronic/vibronic states can matter. “Chemical accuracy,” \(1\) kcal/mol, is approximately **350 cm\(^{-1}\)**; it can be much too loose for spectroscopy.

---

**2C. A 6–12 qubit pilot can validate physics and implementation, not advantage.**

At 12 qubits the entire statevector is only **64 KiB** in complex128; the largest fixed-particle sector has 924 determinants. Aer simulation here is classically trivial.

An honest pilot should:

- use physically generated complex magnetic integrals;
- include correlation, Zeeman and diamagnetic terms;
- compare full complex FCI, HF and sampled-subspace results;
- test gauge-origin invariance;
- include excited-state **energy differences**;
- report support size and every classical diagonalization cost.

Use a small magnetic molecule such as a validated HeH\(^+\) model, or a carefully specified correlated active-space fragment. A hand-added imaginary Pauli coefficient validates software, not stellar atmosphere physics.

---

**3A. The relevant distance is controlled by cuts, not star count.**

Let \(B=d_0\in\mathbb R^{m\times v}\), and let \(C\) contain cycle checks:
\[
A=B\phi+e+\epsilon,\qquad CB=0,\qquad s=CA.
\]

A single corrupted edge gives
\[
s=a\,C_{:e}.
\]

Necessary conditions for noiseless single-edge localization are:

- no zero columns;
- no two columns proportional, because the bias magnitude and sign are unknown.

Equivalently,
\[
d_{\rm eff}:=\min_{z\ne0,\ Cz=0}\|z\|_0\ge3.
\]

If \(C\) spans the complete graph cycle space, then
\[
\ker C=\operatorname{im}B,\qquad
\boxed{d_{\rm eff}=\lambda(G)},
\]
where \(\lambda(G)\) is edge connectivity.

The proof is short: a nonconstant potential changes across at least one cut; every such cut has at least \(\lambda(G)\) edges. A potential equal to one on a minimum cut’s vertex set and zero elsewhere attains that support.

Consequences:

| Topology | Result |
|---|---|
| Tree | No cycle detection |
| Single ring | Detects closure failure; cannot localize an arbitrary single edge |
| Bridge edge | Completely invisible to cycle checks |
| Two-edge cut | Single-edge ambiguity remains |
| Three-edge-connected graph with complete cycle checks | Corrects one arbitrary edge error noiselessly |

For a connected simple graph, the smallest example is **\(K_4\)**:
\[
v=4,\quad m=6,\quad \beta_1(G)=3,\quad d_{\rm eff}=3.
\]
Three independent triangular checks suffice. If the faces fill the cycles, the **cell complex** can have \(\beta_1=0\). Do not confuse graph cycle rank with the homology of the filled complex.

For a three-edge-connected graph,
\[
m\ge\lceil3v/2\rceil,\qquad
\beta_1(G)=m-v+1\ge\lceil v/2\rceil+1.
\]
This count is necessary, not sufficient; connectivity must actually be checked.

**Can your archive build it? Unknown without its actual bridge construction.** The number 130,000 does not answer the question.

The most dangerous construction is
\[
A_{uv}=\hat z_v-\hat z_u
\]
using the same fitted cell means throughout. Then
\[
CA=CB\hat z=0
\]
identically. You can draw \(K_4\) and still have **zero independent closure information**.

Edges need independent estimands, suitably partitioned observations, or explicitly modelled shared covariance. Reusing the same stars and reference estimates does not create independent redundancy.

Finally, **\(d\ge3\) is not sufficient for noisy localization**. Nearly proportional whitened syndrome columns can remain statistically indistinguishable.

---

**3B. Weighted Hodge is GLS expressed geometrically. Sparse assumptions provide the additional inference.**

For covariance \(\Sigma\),
\[
\hat\phi=\arg\min_\phi
(A-B\phi)^\top\Sigma^{-1}(A-B\phi).
\]
Its residual is
\[
r=A-B\hat\phi.
\]
With a complete cycle matrix,
\[
r=\Sigma C^\top(C\Sigma C^\top)^+CA.
\]

Thus the complete cycle syndrome and the GLS residual carry the **same inconsistency information**. The statistic
\[
Q=(CA)^\top(C\Sigma C^\top)^+(CA)
\]
is the GLS residual chi-square, with \(m-v+c\) degrees of freedom under the usual Gaussian, known-covariance assumptions.

This relationship is established Hodge-ranking mathematics, not a new inference principle. [Jiang et al.](https://arxiv.org/abs/0811.1067)

What the formulation can add operationally is:

- anchor-independent closure reporting;
- interpretable local cycle diagnostics;
- explicit separation relative to a chosen face complex;
- sparse robust fitting through a stated error model.

Important limitations:

- \(B\phi\) is **not necessarily the true zero point**. Any integrable systematic bias also lies there.
- A harmonic component is defined by your selected complex. It does not automatically identify a physical hemisphere effect.
- Ordinary GLS/influence diagnostics are already invariant to changing the gauge anchor.
- Changing the face set changes the curl/harmonic split.

For diagonal covariance, the syndrome information for an edge bias is
\[
I_e=\frac{1-h_e}{\sigma_e^2},
\qquad
{\rm SNR}_e=|a|\sqrt{I_e},
\]
where \(h_e\) is GLS leverage in whitened coordinates. As \(h_e\to1\), the edge becomes untestable.

Exact noiseless weighted-\(L_1\) recovery,
\[
\min_e\sum_jw_j|e_j|\quad\text{subject to }Ce=s,
\]
requires the weighted null-space property:
\[
\sum_{j\in S}w_j|z_j|
<
\sum_{j\notin S}w_j|z_j|
\]
for every nonzero \(z\in\ker C\) and every allowed support \(S\).

**Distance three alone does not certify arbitrary weighted-\(L_1\) recovery.** Nor does running IRLS certify the optimum.

MWPM’s standard binary parity-error model is also not your continuous signed parallax-bias model. Use the actual real-valued likelihood or robust regression.

Your supplied \(6.10/2.29=2.66\sigma\) discrepancy is not edge attribution. For 100 independent two-sided tests, a Bonferroni familywise threshold of 1% is approximately **3.89σ**; for 10,000, **4.89σ**. Dependence requires calibrated joint testing.

Use \(\mathbb R\), not \(U(1)\), unless a physical periodic observable exists. Introducing
\[
e^{iA/A_0}
\]
adds an arbitrary scale and wrapping ambiguity to an unwrapped parallax problem.

---

**3C. Kill the present QTDA advantage claim, not all QTDA mathematics.**

A 110-dimensional feature vector is **not a 110-dimensional topological hole** and not evidence for exponential advantage.

For \(N=130{,}000\):

- \(N(N-1)/2\approx8.45\times10^9\) pairwise distances;
- dense distance evaluation involves roughly \(9.3\times10^{11}\) feature contributions;
- landmarking and sparse neighbourhood construction are immediately relevant classical baselines.

For \(N=1024\), there are already
\[
\binom{1024}{3}=178{,}433{,}024
\]
possible triangles.

QTDA must account for simplex-state preparation, membership access, spectral gaps and output precision. Estimating \(\beta_k/N_k\) to additive accuracy \(0.01\) cannot detect one hole among \(10^8\) simplices. Recovering a small absolute Betti number can erase the apparent advantage.

Some relevant regimes admit classical algorithms; others have significant complexity barriers. **“All QTDA is dequantizable” is too strong. “110D Gaia spectra imply useful quantum advantage” is unsupported.** [Advantage analysis](https://doi.org/10.1103/PRXQuantum.5.010319), [complexity limitations](https://arxiv.org/abs/2209.14286)

Verdict for this proposal: **DEAD-END until an explicit complex, observable, access model and resource advantage exist.**

---

**Proposed preregistered gates to execute today**

These thresholds are proposed engineering and scientific acceptance criteria. Freeze them, dataset membership and random seeds before opening results.

| Gate | Exact pass/fail criterion |
|---|---|
| **0. Provenance** | Record source catalogue/release, checksums, columns, units, epoch availability, object identities and overlaps. A local `gaiadr4` label is insufficient evidence of epoch astrometry or a measured WD mass. Missing required data fails that branch. |
| **1. Harmonic validity** | On archived time/scan designs, inject \(e=\{0,0.3,0.6,0.9,0.99\}\). Compare \(H=\{8,16,32,64,128,256\}\) against a high-accuracy Kepler reference at 1,000 fixed trial points. Pass a declared domain only if every tested template has noise-weighted mismatch \(\le10^{-3}\) and \(|\delta\Delta\chi^2|\le0.01\). Otherwise increase \(H\) or narrow the domain explicitly. |
| **2. Exact astrometric statistic** | Compare the Schur/harmonic implementation with direct weighted least squares. Require relative \(v,G\) errors \(\le10^{-8}\) and \(|\delta\Delta\chi^2|\le0.01\). Predeclare rank handling; no post-hoc removal of difficult frequencies. |
| **3. VSH compression** | Across 1,000 fixed injected sky/frequency/polarization combinations, require retained Fisher SNR² \(\ge99\%\) in every case and log-likelihood error \(\le0.1\) in the declared amplitude range. Include the actual mask, scan design and covariance. |
| **4. Quantum phase correctness** | In Aer, test small \(n,q\) circuits with signed residuals against dense complex references. Require block-amplitude error \(\le10^{-8}\), including negative \(y_i\). Then compile a \(q=20\) resource circuit without simulating its full state. Count all preparation, controls, inverses and threshold phases. |
| **5. Quantum advantage** | Produce a bounded threshold polynomial with uniform error \(\eta\le10^{-3}\) outside a predeclared gap. Allocate total algorithm error \(\le0.01\). Pass only if complete projected runtime is **≥10× faster** than the fastest measured matched-accuracy classical pipeline, including condensation. “Fewer gates than Kepler” does not pass. |
| **6. Magnetic Hamiltonian integrity** | At \(B=\{0,10,100,500\}\) MG and three molecular orientations, require \(\|H-H^\dagger\|/\|H\|\le10^{-12}\). Shift gauge origins by \(0,1,5\,a_0\); require energy differences \(\le10^{-7}E_h\) using a gauge-consistent implementation. |
| **7. Nontrivial SQD pilot** | Use 6–12 qubits with at least one case having \(E_{\rm HF}-E_{\rm FCI}\ge10^{-3}E_h\). Test \(10^3,10^4,10^5\) shots, 20 fixed seeds, and noise strengths \(0,10^{-3},10^{-2}\) in a specified model. Require energy error \(\le10^{-4}E_h\) and selected transition/field-shift errors \(\le10^{-5}E_h\), about 2.2 cm\(^{-1}\), in ≥19/20 noiseless runs. |
| **8. SQD usefulness** | At matched support size and total cost, compare quantum-derived samples with classical selected CI and classical sampling. Require **≥2× lower median error** at two support budgets to retain a sampling-benefit hypothesis. Aer success never establishes hardware advantage. |
| **9. Astrophysical relevance** | Propagate mass, radius, temperature and composition uncertainty. On held-out spectra require **≥10% improvement** in a predeclared residual score, with a 95% interval excluding zero. Ground-state energy agreement alone does not pass. |
| **10. Calibration topology** | Build edges from declared estimands; report shared observations and full covariance. Require every target edge to satisfy \(d_{\rm eff}\ge3\) for the actual check matrix. With complete cycle checks, certify global edge connectivity ≥3. Report unidentifiable edges explicitly. |
| **11. Calibration noise calibration** | Run 10,000 null simulations through the entire selection/decoding pipeline. Require no more than 100 false edge declarations for the proposed 1% familywise procedure. Include shared-reference and population covariance. |
| **12. Localization power** | Run 1,000 fixed single-edge injections at each of \(3,5,8\) syndrome-effective σ, stratified across edge types. Require ≥95% correct localization at 8σ and report the 3σ/5σ results without a pass claim. Repeat with two-edge and diffuse biases to measure failure modes. |
| **13. Increment over GLS** | Compare against GLS cycle tests, standardized residuals, leave-one-edge-out influence and robust regression on identical data. Require ≥10 percentage points better localization at matched 1% false-positive control in a predeclared contamination scenario. Otherwise report Hodge as an interpretation layer, not improved inference. |
| **14. QTDA continuation** | Specify \(k\), filtration, simplex count, preparation acceptance, Laplacian-gap bound, absolute output accuracy and complete FTQC resources. Require ≥10× projected advantage over measured sparse/landmark classical baselines. Missing any item fails the quantum branch. |

For **Lean 4.16.0**, prioritize four finite-dimensional statements:

1. \(CB=0\), hence \(C(A+B\chi)=CA\).
2. The complete-cycle GLS residual identity.
3. Complete-cycle \(d_{\rm eff}=\lambda(G)\), and \(d_{\rm eff}\ge3\) implies unique noiseless single-edge correction.
4. The chosen Schur-complement statistic equals direct profiled least squares under explicit rank assumptions.

Require compilation with **no `sorry` and no added axioms**. These proofs certify algebra, not covariance estimates, physical model adequacy or quantum advantage.

**My priority order is #3’s independent-bridge audit, #1’s classical condensation, then #2’s complex-Hamiltonian pilot.** A synthetic failure-recovery success cannot identify the cause of the existing Z2 discrepancy; a 12-qubit SQD success cannot establish hard chemistry; and eliminating multipliers cannot establish a faster search.