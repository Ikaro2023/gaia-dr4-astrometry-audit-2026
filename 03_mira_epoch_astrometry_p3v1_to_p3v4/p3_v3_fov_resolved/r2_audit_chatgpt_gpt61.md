**Verdict: `DOWNGRADE TO INCONCLUSIVE_OR_CONFOUNDED`.**

The evidence supports a substantial, predictive excess **under the fitted sky-projected covariance model** in the large-Mira cohort. It does **not** presently support an independently audited confirmation: the runner omits a required G2 restriction, G3 component-specificity bootstrapping has a conditional rank defect, and the hierarchical calculation is less exact than advertised. These are concrete implementation concerns, beyond the unresolved astronomical confounders.

I restricted inspection to the four named study files, with continuations where tool output was truncated. I did not inspect cached observations, fetch logs, selection code, or previous studies, and did not rerun the analysis. No files or ledger entries were changed. The required project diary could not be written because access is read-only; this conversation records the audit.

## 1. Protocol and code compliance

### What is verified

The current lock and engine SHA-256 hashes **exactly match** the supplied values. The runner explicitly checks both before analysis.

Code inspection supports:

- Strict two-bit FOV decoding and chronological successive-gap visit assignment.
- Raw, uncentered `colour_factor_al` in the fixed-effect design.
- Exact primary `A2=0` nesting and an explicit pure-2D boundary face.
- Whole-visit, chronologically blocked CV, with nuisance transformations and gate activation determined from training observations.
- Predictive covariance including fixed-effect estimation uncertainty.
- Lower-triangular Cholesky simulation and matching primary observed/bootstrap fitting routines.
- Correct propagation of covariance through the visit-averaging operator, including projected jitter.

The results JSON records 200 analyzed stars, no drops, 200 valid five-fold CV results, no primary colour-factor drops, and the stated determinism results. These are **recorded outcomes**, not independently reproduced outcomes.

**I cannot certify pre-unblinding chronology or zero post-unblinding changes from matching present-day hashes.** The runner itself is not among the lock’s hashed code entries. It also checks the lock and engine hashes, but does not itself verify the frozen metadata and photometry hashes before reading inputs. The supplied overlap and selection-integrity statements remain outside this inspection’s independently verified scope.

### Material finding A: the G2 comparison does not implement its lock

The lock requires:

> “LARGE > MED Mann-Whitney p < 0.05 in overlapping G regime!”

[Runner lines 427–429](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/05_run_locked_p3v3_analysis.py:427) instead compare **all 65 large Miras with all 30 medium Miras**. The resulting unrestricted p-value feeds `g2_dose_ok`.

The BP–RP overlap calculation is a separate correlation and does not satisfy the G-overlap requirement.

**Consequence:** `G2=True` is not fully supported by the specified implementation. The lock also leaves “overlapping G regime” insufficiently operationalized; an interval chosen now must be disclosed as a post-audit interpretation, not represented as a previously fixed rule.

### Material finding B: component-specificity bootstrap can residualize against the wrong space

The point estimate uses least squares, which accommodates rank deficiency. The bootstrap instead uses unpivoted reduced QR and projects against **every returned Q column**, without determining numerical rank: [runner lines 83–94](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/05_run_locked_p3v3_analysis.py:83).

If `frac_hw_gated` is constant, its ranked column duplicates the intercept. QR can then introduce an arbitrary orthogonal completion, and projecting against it removes variation outside the actual control-column space. Even a variable supported by very few exceptional stars can become constant in bootstrap samples.

This is a **conditional implementation defect**; its realized impact requires checking cached covariate ranks. The narrowest gating margin is versus jitter, with a lower confidence bound of only `+0.0327`.

A necessary correction to the prompt: **median 1.00 in each subpool does not establish exact invariance.** The JSON’s nonzero likelihood ratios for this coefficient are also inconsistent with an exactly constant centered column under perfectly solved optimization. Sparse variation, numerical failure, or both must be distinguished.

### Material finding C: G3 is not an exact hierarchical REML calculation

[Engine lines 498–526](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_v3_fov_resolved/p3v3_engine.py:498) integrate interpolated **per-star profile likelihoods** against a Gaussian distribution of log amplitude.

That is a working hierarchical profile-likelihood construction. It does not integrate the per-star covariance nuisance parameters, and no population-regression REML correction is implemented.

Additional concerns:

- Exact zero amplitude is mapped to finite `log10(sigma)=-3.6`; subsequent interpolation and integration do **not** preserve an exact probability atom at zero.
- The latent distribution is integrated only over a finite amplitude interval.
- `tau >= 0.05 dex` is imposed. The primary estimate, `0.0549`, is close to this floor; several sensitivities hit it.
- Positive-amplitude profiles use one warm-start path, a 60-iteration budget, and no explicit pure-2D face at every grid point.
- Optimizer success and gradient convergence are not required before retaining likelihoods.
- Bracketed endpoints establish numerical crossings of the implemented objective. They do **not** establish frequentist coverage.

These issues do not prove that the positive radius association disappears. They prevent treating its reported precision and p-values as independently validated “exact” hierarchical inference.

### Other limitations

- The visit covariance allows any correlation **with equal marginal variances in the two FOVs**:
  \[
  \operatorname{Var}_{+}=\operatorname{Var}_{-}=s_{\rm fov}^{2}+s_{\rm vcom}^{2}.
  \]
  It is not a fully general bivariate covariance.
- The W transformation is implemented correctly, but its optimizer lacks the primary fit’s explicit zero-`A1` boundary search. “Exact operator” does not mean exact optimization.
- The Cholesky-diagonal ratio guard is not a true condition-number calculation.
- The single-hardware-gate refit passes `hw_gates=None`, activating the engine’s **photometric-threshold fallback**. Its data still have one hardware gate, but the refit is not free of gate-proxy nuisance columns.
- Primary bootstrap size is 100; single-gate and gap sensitivities use 50 and 40, respectively. Their calibration precision should be reported separately.
- I found no direct held-out-astrometry leakage in the CV routine. Upstream photometry matching, transit independence, and archive error construction were not inspected.

## 2. Adversarial confounder critique

| Issue | What survives the attack | What remains unresolved |
|---|---|---|
| **Gate 4 × extreme redness** | Within-Gate-4 gradients and single-gate persistence weaken a simple gate-transition explanation. | Constant-gate, time-dependent chromatic PSF errors remain possible. There is no adequate compact, equally red Gate-4 control population. |
| **Nearly invariant `frac_hw_gated`** | It records whether observations are gated. | It cannot meaningfully distinguish Gate 4 from Gates 7/8, or characterize gate-specific chromatic response. “Adjusted for hardware gating” overstates this covariate. |
| **Radius dose-response** | The monotonic amplitude pattern is substantial. | Brightness, colour, pulsation, dust, precision and detection thresholds also change across tiers. Rank tests on fitted amplitudes do not propagate their heterogeneous uncertainty or boundary masses. |
| **Component specificity** | The fitted 2D component carries more radius association than the listed nuisance components. | Those components share one decomposition. Unmodelled scan-dependent errors can preferentially enter the component whose kernel resembles them. This is not external physical identification. |
| **Visit-gap and W agreement** | These weaken explanations based only on short-visit antisymmetric offsets. | Gap tests may barely change the partition; that must be counted. W uses the same data and modelling assumptions, and its median LRT is only 1.214. |
| **Cross-star dependence** | LOSO shows the result is not attributable to one star. | Independent star-level bootstrap combinations do not represent shared spatial, temporal or calibration errors. LOSO does not test a systematic shared by many stars. |

### Radius proxies and the slope discrepancy

`gamma_midIR=1.542` has a reported interval excluding one. **Within this working model, it does not support a universal constant fractional displacement.** The 2MASS interval includes one, but overlapping intervals do not establish that the two slopes differ significantly; their estimates are strongly dependent.

Independent instruments provide an independent measurement channel, **not an independent physical nuisance budget**. Unsaturated mid-IR flux is still a flux-derived radius proxy, potentially influenced by circumstellar emission, molecular opacity, temperature, pulsation phase and catalogue cross-calibration. A correlation of `+0.940` with 2MASS cannot establish that either proxy measures unbiased photospheric radius.

All large Miras carrying the cited K-band saturation flag further limits interpreting 2MASS agreement as clean validation. Bright-AGB 2MASS reliability problems are documented in observational work, although that does not quantify the bias in this particular sample. [Magnus et al., 2024](https://www.aanda.org/articles/aa/pdf/2024/11/aa50677-24.pdf)

The significant `col_span_95_5` term and negative `log_sig_al_pred` coefficient admit several explanations: residual chromaticity, imperfect proxy calibration, genuine pulsation-related structure, covariate suppression, and selection/detectability effects. **Their signs do not uniquely identify any one explanation.** Their instability between radius proxies is a warning against a precise physical scaling law.

The secondary PL-derived radius/parallax regression is not independent mechanistic confirmation: both predictors inherit period–luminosity assumptions, and it was correctly designated non-gating.

### Timescales, binaries and dust

An `ell2/P≈0.705` ratio is compatible with several processes tied to pulsation or the observing window. A Matérn correlation length is **not** a measured convection turnover time or orbital period.

Approximately one-quarter of significant stars reaching 600 days means those timescales are censored by the search boundary. Amplitude, correlation length and fitted acceleration can trade off there.

Acceleration filtering does not exclude binaries: orbital orientation, phase, period and covariance absorption affect its power. Likewise, zero multipeak/blending flags do not exclude unresolved companions or asymmetric circumstellar emission.

The two Cepheid outliers are **binary candidates**, not established orbital binaries from these statistics alone. Their summed-LRT anomaly must remain visible. The preregistered Stouffer control gate passes, but the broader statement “the controls show no excess” is false.

Convection can generate photocentre variability; simulation-based predictions establish plausibility, not identification of this study’s signal. [Chiavassa et al., 2022](https://www.aanda.org/articles/aa/pdf/2022/05/aa43568-22.pdf) Dust scattering could also produce real sky motion while invalidating a specifically photospheric-convection interpretation.

### Significance ceiling

`emp_Z=12.38` is a standardized distance from the simulated null mean. **It is not a demonstrated 12.38-sigma Gaussian tail significance.**

The reported probability is the plus-one floor after zero exceedances in 20,000 combinations. Conditional on the empirical null table, zero exceedances give an approximate one-sided 95% upper bound of `1.5×10⁻⁴` on its exceedance probability. Neither calculation includes uncertainty from the small per-star bootstrap tables, fitted-null misspecification, or shared calibration errors.

## 3. Audited verdict and DDRA disposition

**`DOWNGRADE TO INCONCLUSIVE_OR_CONFOUNDED`.**

This is not rejection of the observed excess. Positive blocked CV, distributed cohort evidence and single-gate persistence make the phenomenon worth retaining. The downgrade follows from an unimplemented mandatory G2 restriction, unresolved G3 implementation/calibration concerns, and incomplete instrumental discrimination.

Recommended ledger fields:

| Field | Exact recommended value |
|---|---|
| `study_id` | `P3-v3` |
| `locked_reported_verdict` | `CONFIRMED_2D_SKY_EXCESS` |
| `r2_audited_classification` | `INCONCLUSIVE_OR_CONFOUNDED` |
| `evidence_status` | `POSITIVE_MODEL_CONDITIONAL_EXCESS_WITH_IMPLEMENTATION_FINDINGS` |
| `mechanism_status` | `UNIDENTIFIED` |
| `quantum_claims` | `0` |

These are recommended labels, not a claim about an inspected DDRA schema.

**Allowed claim:** In the selected fresh Golden-Sample cohort, the implemented analysis reports improved prediction from a sky-projected correlated component in large Miras and a positive association with angular-radius proxies.

**Disallowed claims:** fully verified preregistration compliance; instrument-independent confirmation of physical 2D motion; a validated universal radius law; proof of convection; exclusion of binaries or dust; 12.38-sigma discovery; or prevalence estimates for the general Mira population.

Preserve the original locked output unchanged and append the R2 disposition. Do not silently replace the historical verdict.

## 4. Three targeted checks before archiving

These are diagnostic supplements, not permission to change the locked output.

1. **Recover the missing G-overlap comparison.** On cached per-star results, report the common observed `med_G_ep` support of LARGE and MED, retained counts, median amplitudes and one-sided Mann–Whitney result. Report Gate-4 occupancy and colour balance within it. Document any original interval definition; otherwise explicitly label the interval interpretation post-audit.

2. **Audit control ranks and recompute component specificity.** Report `frac_hw_gated` unique values and counts, control-matrix singular values, and rank loss across bootstrap resamples. Repeat the 5,000 paired star bootstraps using rank-aware SVD/least-squares residualization consistently for point estimates and resamples. Report all three gating intervals, especially versus jitter.

3. **Stress-test G3 using cached profiles.** Refit with finer integration grids, alternative zero-coordinate floors and a lower `tau` floor, recording slope/CI changes and boundary hits. Also flag cached profile likelihoods exceeding the reported unrestricted optimum beyond numerical tolerance. This tests numerical dependence; it does not by itself validate hierarchical coverage.

## 5. Mandatory verbatim caveats

- “The locked software reported CONFIRMED_2D_SKY_EXCESS, but independent R2 review classifies the evidence as INCONCLUSIVE_OR_CONFOUNDED because protocol and inference implementation issues remain unresolved.”
- “The excess is conditional on the adopted covariance model; residual Gate-4–colour systematics and shared calibration errors have not been excluded.”
- “The angular-radius predictors are photometric proxies, and their calibration, saturation, pulsation and circumstellar-emission uncertainties are not fully propagated.”
- “Neither the fitted sky-projected component nor its timescale establishes convective photocentric motion; unresolved binaries and asymmetric circumstellar emission remain viable alternatives.”
- “emp_Z is not a Gaussian discovery significance, and the reported Monte Carlo probability is limited by finite bootstrap calibration and simulation resolution.”

## 6. Quantum labeling

**Strictly classical: confirmed within the inspected scientific specification and implementation. Zero quantum claims.** The inherited directory name is not scientific evidence or a quantum interpretation.