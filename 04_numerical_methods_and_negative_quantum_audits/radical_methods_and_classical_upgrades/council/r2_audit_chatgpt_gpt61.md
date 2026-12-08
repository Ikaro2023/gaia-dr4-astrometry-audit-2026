**Binding verdict: `HOLD_PENDING_FIXES`.** The package contains useful numerical checks, but its QSO confidence bound, formal-proof descriptions, and several physics/advantage claims exceed the evidence inspected.

This was a blind, read-only spot audit of the cited scripts, JSON outputs, Lean source and axiom log. I did not consult another reviewer’s report, rerun the experiments, or independently compile Lean. No files or diary were written because this session permits reading only.

## 1. Verified vs Suspect Numbers/Formulas

| Item | Audit result |
|---|---|
| Schur identity | **Verified algebraically:** \(G=Z^\top Z-(Q_b^\top Z)^\top(Q_b^\top Z)\), provided \(Q_b\) has orthonormal columns. The trigonometric reconstruction is consistent with the displayed four-column design. |
| NUFFT accuracy | JSON matches the quoted \(v,G,\Delta\chi^2\) errors. However, Gaussian spreading is approximate, and **both implementations add \(10^{-10}I\)**. Agreement establishes agreement with a regularized reference, not exact unregularized WLS. |
| NUFFT error metric | `rel_err_v` and `rel_err_G` are global maximum absolute errors divided by global maximum reference magnitudes. They are **not uniform per-frequency relative-error bounds**, especially near singular frequencies. |
| NUFFT timing | Reported throughput is arithmetically consistent. Each size receives one timed execution; single-core execution, repeatability and extrapolated performance were not established by the inspected timing code. |
| Kapteyn truncation | The stored values support rejecting the advertised high-eccentricity \(H=8\) approximation. “Required \(H\)” means first passing value on the tested discrete grid, not the exact minimum. “Only up to \(e=0.30\)” is not an established continuous boundary. |
| Signed LCU | The source extracts exact statevector amplitudes for 16 frequencies. This supports an ideal algebraic unit test, not shot-based estimation accuracy, executable hardware cost, or QSP advantage. |
| Quantum crossover | \(19(1600)(3456)=105{,}062{,}400\) and \((\pi R t_Q/4)^2\simeq7.45\times10^{14}\) are arithmetically correct **under the assumed model**. They are not a measured crossover or a quantum lower bound. |
| QSO pooled interval | \(-88.65+1.96(79.03)=66.25\), consistent with 66.24 after unrounded inputs. **79.03 is explicitly `se_indep`, not a pooled jackknife SE.** Its use does not establish a calibrated spatial-covariance confidence bound. |
| \(Z2\) propagation | \(\sigma^2=2.29^2+V(1/8+1/6)\) reproduces \(-1.23\sigma\). Its applicability is unproved: independent, equally weighted fields and an uncancelled floor are assumed. |
| Graph identities | Hodge/GLS agreement and \(r=\Sigma C^\top(C\Sigma C^\top)^+CA\) are consistent with the stated model. Numerical SVD residuals near machine precision are numerical checks, not exact certificates. |
| Null calibration | 109/10,000 is compatible with a nominal 1% rejection rate. The calibration applies to **L2 max scores on \(K_{3,3}\)** under independent Gaussian edge noise, not automatically to LAD, \(K_6\), or the real graph. |
| L1 versus L2 | The paired two-edge experiment supports the quoted empirical gains for its selected configurations. The single-edge comparison uses 1,000 L2 trials versus 300 L1 trials; “slightly beats” needs a matched comparison and uncertainty. |
| Magnetic benchmark | The gauge-energy difference and SQD/HCI error ratios match stored outputs. The claimed Hermiticity bound **\(\le10^{-14}\)** does not: stored pre-symmetrization errors reach approximately \(5.83\times10^{-14}\). |
| White-dwarf bounds | The displayed \(g=GM/R^2\), \(v_{\rm gr}=GM/(Rc)\), unit conversions and local derivative propagation are consistent. The 0/19 result is conditional on the adopted mass–radius relation and supplied uncertainties, including `evgr_obs_sim`; it is not 19 independent empirical measurements of achieved \(\log g\) precision. |

Two statistical problems materially affect Method #3:

- **The binwise “jackknife” is not a proper delete-region implementation.** `04:85–96` assigns each pair to the tile containing its first endpoint. Deleting a tile therefore leaves pairs involving objects in that tile through their second endpoint. The fitted global mean is also held fixed. This does not cleanly remove the region’s contribution.
- **The \(Z2\) sensitivity calculation omits the decisive cross-covariance.** For a magnitude difference, the required expression is
  \[
  \operatorname{Var}(\bar x_{\rm mid}-\bar x_{\rm faint})
  =\operatorname{Var}(\bar x_{\rm mid})+
  \operatorname{Var}(\bar x_{\rm faint})-
  2\operatorname{Cov}(\bar x_{\rm mid},\bar x_{\rm faint}).
  \]
  The script itself acknowledges common-mode cancellation. Consequently, “proving a floor capable of relaxing \(Z2\)” must become **an illustrative uncancelled-floor sensitivity scenario**.

Shared objects alone do not necessarily invalidate the independent-pair formula under a zero-mean independent-noise null. The problem is presenting that restricted formula as coverage for the spatially correlated alternative being investigated.

## 2. Lean 4 Audit

The inspected source contains substantive valid-looking statements and no admitted proof among the nine audited declarations. The stored log reports no `sorryAx`, `Classical.choice`, or custom axioms. Several declarations depend on standard **`propext` and `Quot.sound`**; the package is not wholly axiom-free.

| Declaration(s) | Actual formal scope |
|---|---|
| `cycle_gauge_invariance` | Finite **integer** matrix identity conditional on \(CB=0\). Does not formalize real-valued weighted GLS or covariance propagation. |
| `k4_exact_CB_zero`, `k4_unique_single_edge_identifiable` | Concrete \(K_4\) certificate and noiseless recovery of a nonzero **integer** single-edge bias. Non-vacuous. No general connectivity/recovery theorem is proved. |
| `ring4_exact_CB_zero`, `ring4_counterexample_not_identifiable` | Concrete cycle certificate and explicit indistinguishable single-edge corruptions. Non-vacuous. |
| `lcu_cauchy_schwarz_alpha_bound` | Integer-list squared Cauchy–Schwarz inequality. Does not formally define real norms, division or square roots. The advertised \(\alpha\) conclusion additionally requires a nonzero vector. |
| `phase_bit_decomposition_additive` | Integer binary-expansion identity. Does not prove equality of complex exponentials, synthesized rotations, or an approximation/cost bound. |
| `sqd_rayleigh_ritz_lower_bound` | Restricts an **assumed global lower bound** to an arbitrary map’s image. No Hermitian operator, eigenvalue or Rayleigh quotient is constructed. |
| `sqd_nested_subspace_monotone` | Combines an assumed lower bound on one domain with an attained value from another. No linear subspace or spectral minimum is formalized. |

**Conclusion:** no identified logical contradiction; substantial **scope inflation** in the descriptions. The last two theorems are sound elementary implications, not independent formal proofs of complex-Hermitian Rayleigh–Ritz theory.

## 3. DDRA Epistemic & Claim-Boundary Audit

- **Quantum Method #1:** Rejecting the proposed implementation is defensible. Universal “quantum speedup falsified” is not. The crossover extrapolates fixed throughput far beyond measurements and uses a fixed 20-bit register despite \(M^*>2^{49}\); resource costs must scale consistently with search size and precision.
- **Classical NUFFT:** Retain as a provisional implementation benchmark. Describe an exact Schur formulation evaluated approximately on a uniform frequency grid, with explicit regularization and conditioning limitations. The JSON phrase **“VALIDATED BREAKTHROUGH UPGRADE”** lacks supporting novelty evidence.
- **AC-SQD:** The inspected “HCI” baseline uses \(|Hc|/\max(|E-H_{aa}|,10^{-3})\) and greedy batch additions. This is a deterministic selected-CI heuristic, not the conventional heat-bath selection criterion. Rename it or justify the attribution.
- **Magnetic physics:** Nonzero imaginary entries do not prove irreducible complexity. Fixed \(S_z\) sectors do not by themselves certify singlet/triplet total spin. “Correlation energy” is measured against the minimum diagonal determinant in one-electron orbitals, not an optimized Hartree–Fock reference. **692.8 MG is linear interpolation between 500 and 750 MG**, not a resolved crossing calculation.
- **Aer fairness:** The noiseless added block preserves measurement probabilities, as advertised. However, exact-FCI probability sampling is not an upper bound on every possible SQD selection strategy, and this one-layer noise model is not a rigorous lower bound on hardware error.
- **AstroQEC:** Classical attribution is appropriate. \(2k<\lambda\) supplies a uniform noiseless identifiability condition in the relevant graph model; violating it does **not** predict failure for every corruption. The stored mixed-sign \(K_{3,3}\) recovery successes demonstrate this distinction.
- **QTDA:** A workload-specific dead end is permissible; a universal complexity rejection is not established by the single verdict string inspected. Berry et al. discuss conditional quantum advantages, so their paper does not itself prove this particular workload impossible. [Primary paper](https://journals.aps.org/prxquantum/pdf/10.1103/PRXQuantum.5.010319)

The local Gaia filenames and source IDs were not independently traced to archive queries or checksummed acquisition records. Thus “real DR4” provenance remains outside this spot audit.

## 4. Severity-Tagged Findings

| Severity | Finding and required correction |
|---|---|
| **P0** | QSO confidence/coverage claim is unsupported. Recompute pooled uncertainty with a defensible region-deletion protocol and report its limitations. |
| **P0** | Empirical relaxation of \(Z2\) is not established. Supply the actual weighted covariance propagation across fields and magnitude tiers, or label the calculation solely as sensitivity analysis. |
| **P1** | Replace exact-WLS claims with the implemented approximate, regularized calculation; document near-singular handling and actual acceptance metrics. |
| **P1** | Recast quantum resource estimates as conditional projections with consistent register size, precision and search assumptions. |
| **P1** | Correct Lean scope descriptions, selected-CI attribution, spin labels, correlation-energy reference, interpolated crossing precision and Hermiticity bound. |
| **P1** | Restrict SQD and QTDA dead ends to the tested proposals; distinguish empirical non-advantage from impossibility. |
| **P1** | Report uncertainty for recovery gains. A 21-point observed gain in 300 trials does not establish a population gain of at least 20 points. |
| **P2** | Qualify sparse-grid eccentricity thresholds, asymptotic \(\sqrt{2n/\pi}\) comparison, single-run timings and numerical “EXACT PASS” labels. |

## 5. Binding Verdict

| Proposed DDRA entry | Disposition |
|---|---|
| `gaia_dr4_quantum_phase_compiled_lcu_qsp_astrometry` | **HOLD_PENDING_FIXES** — retain negative result; bound resource and falsification claims. |
| `gaia_dr4_exact_schur_nufft_1d_astrometric_periodogram` | **HOLD_PENDING_FIXES** — disclose approximation, regularization and validation scope. |
| `gaia_dr4_ac_sqd_magnetic_wd_advantage` | **HOLD_PENDING_FIXES** — correct baseline/physics descriptions and restrict inference. |
| `gaia_dr4_astroqec_hodge_l1_calibration_audit` | **HOLD_PENDING_FIXES** — resolve QSO uncertainty and \(Z2\) propagation blockers. |
| `gaia_dr4_apxp_110d_qtda_speedup` | **HOLD_PENDING_FIXES** — attach a workload-specific resource argument or downgrade to “advantage not demonstrated.” |

**Package verdict: `HOLD_PENDING_FIXES`.**