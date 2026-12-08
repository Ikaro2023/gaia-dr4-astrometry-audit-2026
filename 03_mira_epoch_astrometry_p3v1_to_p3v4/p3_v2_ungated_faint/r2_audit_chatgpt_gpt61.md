**I endorse `NEGATIVE_NO_UNGATED_2D_SIGNAL` as the locked protocol’s outcome. I do not endorse a bug-free statistical certification, definitive exclusion of large astrophysical signals, or a confirmed Gaia-wide instrumental discovery. My ledger recommendation is Option B: `NEGATIVE / INSTRUMENTAL_BARRIER_DIAGNOSED`, with the mechanism explicitly marked provisional.**

I completed four targeted local inspections and independently verified the preregistration SHA-256. This is an independent post-experiment review, not a strictly blind review: your prompt disclosed the results and proposed interpretation before inspection.

The inspection establishes code/report consistency where described below. It does not independently reproduce the experiment, establish archive provenance, or verify historical blinding. The workspace is read-only, so I could not save the requested project diary.

**1. Code and statistical integrity**

Several foundations are correct:

- **REML:** The restricted Gaussian likelihood has the correct covariance determinant, fixed-effect determinant and residual quadratic form. Comparing covariance models with the same seven fixed-effect columns is appropriate.
- **Projected sky covariance:** \(A_2^2 k(t,t')\cos(\psi-\psi')\) correctly represents two independent, isotropic sky-coordinate GPs projected along scan. Consequently, \(\sigma_{\mathrm{2D}}=\sqrt{2}A_2\) is internally consistent.
- **Cholesky simulation:** `np.linalg.cholesky(S)` followed by `L @ z` generates the intended Gaussian covariance. Omitting the fitted fixed-effect mean is legitimate because REML is invariant to adding a vector in the fixed-effect column space.
- **Predictive covariance:** The CV calculation includes the appropriate uncertainty in the flat-prior fixed effects. Nuisance centering and scaling use training observations.
- **Decision table:** The implemented Boolean conditions agree with the inspected locked table. The reported results select its negative branch.

However, **“mathematically sound and free of implementation bugs” is not an acceptable certification.** I found substantive qualifications.

**The claimed exact nesting is implemented using an inconsistent fallback.** At lines 190 and 212, `fit_m3_sum` associates the *null* likelihood with parameters having \(A_2=0.003\), rather than \(A_2=0\). Those parameters generally do not produce that likelihood. Returning this fallback makes the subsequent nesting assertion pass by construction.

This can produce exact zero LRTs while reporting a nonzero floor amplitude and using its covariance for prediction. The small floor may make the numerical discrepancy small, but the representation is incorrect. A proper implementation should retain an explicit zero-amplitude submodel, or evaluate the actual floor-model likelihood consistently. It also means the 70.3% zero-LRT frequency cannot be interpreted entirely independently of this implementation.

**The hierarchical confidence-interval search is defective.** At lines 648–656, the code stops expanding after roughly 4.5–4.75 coefficient units even if it has not bracketed the likelihood threshold. It then bisects anyway and returns a finite endpoint. It also evaluates fixed coefficients outside the full model’s \([-5,5]\) optimization bounds.

The results expose the problem: some coefficients estimated at \(+5\) have reported intervals starting at \(+0.25\), despite nonsignificant tests of zero; analogous inconsistencies occur at \(-5\). Such intervals cannot be accepted as ordinary 95% profile-likelihood intervals. **The reported hierarchical intervals require recomputation.** This does not establish that the primary gamma interval specifically failed to bracket; it establishes that the procedure cannot certify it.

**The “extended tail” is an approximation, not an extended likelihood calculation.** At lines 559–565, likelihood profiles below the original \(A_2=0.003\) grid are held constant using `np.interp(..., left=pi[0])`. No new stellar fits are calculated there. A flat continuation can approximate the small-amplitude limit, but the approximation and sensitivity to its lower endpoint must be demonstrated.

The hierarchical objective integrates *profiled* stellar likelihoods against a lognormal population distribution. It is not a full joint marginal likelihood over stellar nuisance hyperparameters, nor conventional population-level REML. Its analytic gradients appear correct for that objective; the terminology and uncertainty claims are stronger than warranted.

**Boundary behavior signals weak identification.** The repeated \(\tau=0.050\)-dex solutions do not establish intrinsically homogeneous stars. With most amplitudes at their floor, the data can provide little information about population scatter or slope. Hard coefficient bounds, finite integration limits, predictor collinearity and the assumed tail continuation can determine the solution. A nonsignificant gamma is not evidence that gamma equals zero.

**The empirical calibration is useful, but not exact.**

- Simulated stellar fits use `fast=True`; observed fits use the more extensive search. The 40-star diagnostic is reassuring but not a comprehensive convergence assessment.
- Observed ranks use \(B\) reference draws; simulated ranks use leave-one-out \(B-1\) references. These distributions are close, not identical.
- Twenty thousand combinations resample only **100 bootstrap realizations per star**. They do not create 20,000 independent fitted realizations per star.
- Independent resampling across stars omits shared attitude/calibration covariance.
- The procedure remains conditional on a fitted Gaussian null that the subsequent diagnostics suggest is misspecified.

The negative standardized Z is evidence that observed LRTs are unusually *smaller* than this fitted-null prediction. It is a model-adequacy warning, not extra-strength proof of absent convection.

There is also a minor protocol deviation: the inspected lock specifies **10,000** combined Monte Carlo draws; the execution uses **20,000**. Increasing precision is reasonable, but “exact execution verbatim” needs this disclosed.

**Other material limitations:**

- Bare `cf_al` is genuinely absent. `dC*cf_al` does not replace a constant effective-colour offset multiplying `cf_al`. Gaia documents this factor as a derivative with respect to effective wavenumber, not BP−RP, and says it contains PSF/LSF colour dependence only. Polynomial BP−RP nuisance terms therefore do not constitute a complete chromatic correction. [Gaia DR4 epoch-astrometry documentation](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_astrometry/ssec_dm_epoch_astrometry.html)
- Optimizer success flags are not systematically enforced, and warnings are globally suppressed. Multistart and reproducibility do not prove convergence.
- These are training-refitted blocked CV scores. “Exact” describes the conditional Gaussian calculation, not integration over hyperparameter uncertainty; there is no separate inner CV loop.
- The 34 “matched” pairs remain badly imbalanced: the lock reports BP−RP SMD **2.43**, G−K SMD **2.76**, and G SMD **−0.91**. This is not a well-balanced causal comparison.
- Excluding “binary-like” stars partly excludes on the fitted outcome itself: \(\sigma_{\mathrm{2D}}/\theta_R>0.30\). That sensitivity analysis cannot independently validate amplitude scaling.
- Photometric \(G\ge11\) is an operational gate proxy, not direct verification of every observation’s hardware gate. Likewise, `K_qflg=='A'` alone should not be described as proof of completely saturation-free photometry.

The hash matches. It establishes current file identity, not when the file became immutable. Selection blinding, zero historical overlap and data provenance need the underlying timestamped records and inputs; they remain unverified within this inspection budget.

**2. What the verdict establishes—and does not**

The evidence supports this conclusion:

> In the inspected cohort, the locked transit-level model fails to establish an additional projected 2D GP component with predictive benefit, radius scaling and matched-cohort support.

All three gates fail. LARGE_A’s negative CV provides evidence against this model’s predictive usefulness under the specified scoring scheme. That is a meaningful negative method result.

I would reject **“definitively falsifies observability”** as a general statement. It establishes failure of the specified protocol on these data, not impossibility of detection with another valid model, kernel, calibration or sampling design.

I would also reject **definitive exclusion of every ≥0.35–0.50 \(\theta_R\) signal**. The inspected real-noise table reports:

| Injected fraction | Fraction with LRT > 2.7 |
|---|---:|
| 0.00 | 4% |
| 0.10 | 4% |
| 0.20 | 12% |
| 0.35 | 16% |
| 0.50 | 32% |

These are weak detection rates, and the diagnostic does not provide replication counts, uncertainty intervals or power for the complete three-gate decision rule. It therefore supplies neither a calibrated upper limit nor a definitive population exclusion. Large-signal exclusion would require inversion of validated tests or suitably calibrated upper confidence bounds.

Conversely, P3-v2 **does not rule out 5–11% radius-scale convection**. Its diagnostic reports essentially no discrimination at 10% injection. The conversion from published photocentre statistics to this model’s \(\sqrt{2}A_2\) must also be checked explicitly: radial displacement statistics, coordinate RMS and total vector RMS are not interchangeable.

The defensible interpretation is **a failed detection protocol with evidence of a substantial noise/modeling barrier**.

**3. PFOV–FFOV diagnosis and visit collapse**

The reported pattern is compelling: negative short-lag opposite-FOV association, positive same-FOV association, small cross-visit association, and larger amplitudes in redder cohorts. It deserves investigation.

But the inspected diagnostic is a summary JSON, not the generating code or residual data. **I cannot certify its −21.3σ significance or physical attribution.**

Three distinctions are essential.

First, the quoted \(z=\mathrm{mean}/\mathrm{SE}\) requires a valid SE. Pairs reuse stars, visits and potentially individual observations; global calibration errors can couple stars. Pair-count-based independence could substantially overstate significance. Validation needs clustering by star/visit and assessment of shared observing-time dependence, plus disclosure of the post-unblinding search over lags and statistics. The reported “autocorrelation” also needs its estimator defined.

Second, lag agreement verifies an alternating FOV partition more directly than its absolute labels. Official ESA software extracts a two-bit field with `(transit_id >> 15) & 0x03`. The study’s one-bit convention should be reconciled explicitly with the applicable encoding. Reversing labels would preserve the anticorrelation and cancellation result. [ESA transit-ID decoding implementation](https://esa.github.io/gaia-supdate/_modules/gaiasupdate/utils.html)

Third, the mechanism is **not uniquely identified**. Plausible candidates include:

- Colour-dependent centroid/LSF errors interacting with CCD row, across-scan position, window configuration and observing epoch.
- An omitted effective-colour term plus more complex FOV-dependent chromatic calibration.
- Differential FOV/basic-angle effects or time-dependent attitude/calibration residuals.
- Source structure, crowding, residual construction or aggregation effects.

Gaia calibration explicitly depends on FOV, CCD, across-scan position and time; basic-angle variations are also established astrometric concerns. These make the proposed mechanisms plausible, not demonstrated here. [Gaia astrometric calibration](https://doi.org/10.1051/0004-6361/201832727), [basic-angle analysis](https://doi.org/10.1051/0004-6361/201730781)

The 40-second scatter strongly disfavors convection as the origin of that rapid component, **provided deterministic CCD-to-CCD geometry and astrometric motion were removed correctly**. It does not uniquely prove extreme-red LSF error. Moreover, establish that 0.165 and 0.040 mas describe comparable quantities: individual-CCD scatter and uncertainty of a nine-CCD transit mean differ. Gaia’s formal epoch errors can include calibration noise as well as centroiding uncertainty. [Gaia uncertainty definitions](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_astrometry/ssec_dm_epoch_astrometry.html)

The “83% explained variance” is also too strong. Numerically,
\[
(0.3023/0.3326)^2\simeq0.826.
\]
A squared RMS ratio is not automatically causal explained variance. Even independent equal-variance paired noise places half the variance in the half-difference. Attribution needs a defined generative model, matched weighting and preferably held-out prediction.

The colour ladder is monotonic across **seven cohort summaries**, encompassing 396 prior stars? No: the listed cohorts total **396?** The inspected entries are 61, 20, 11, 75, 99, 69 and 61, which total **396**. Thus the JSON’s “421 stars” description is internally inconsistent with its displayed ladder. Regardless of that discrepancy, cohort-level monotonicity does not establish an individual-star colour relation independent of magnitude, population and sky location.

**The visit-collapsed result must remain strictly non-confirmatory.** It changes the data and analysis after discovering the pattern. LARGE_A has a positive in-sample combined statistic but negative CV and no supported radius slope.

One correction: the diagnostic JSON gives **XL median CV = +0.0432, p=0.8209**. That is nonsignificant, not negative.

A valid follow-up must propagate averaging through the observation model:
\[
y'=Wy,\qquad X'=WX,\qquad S'=WSW^\mathsf{T}.
\]
It must preserve unequal weights, missing FOVs, temporal separation and scan-direction changes. Averaging cannot be assumed to cancel only instrumental error while preserving the desired signal. The jitter floor is a warning about identification or covariance specification; alone, it does not prove over-parameterization.

**4. DDRA classification**

Recommend **Option B**, with this exact record:

> `NEGATIVE / INSTRUMENTAL_BARRIER_DIAGNOSED` — Locked P3-v2 transit-level protocol negative; FOV-dependent residual structure provisionally diagnosed; physical mechanism, significance calibration and visit-level recovery unconfirmed.

Option A overstates finality. The transit-level protocol can be marked **closed as unsuccessful**, while the astrophysical question remains open. Any visit-level follow-up needs a new preregistration and independent validation sample; the 421/396-star diagnostic population cannot become fresh confirmation data.

**5. Mandatory verbatim caveats**

1. “P3-v2 is a negative result for the specified locked transit-level analysis and does not demonstrate the absence of AGB convection.”
2. “The reported real-noise power checks do not establish definitive exclusion of signals at 0.35–0.50 times the stellar angular radius.”
3. “The hierarchical confidence intervals require recomputation because the implemented search can return finite endpoints without bracketing the likelihood threshold.”
4. “The PFOV–FFOV residual pattern is a post-unblinding finding; its quoted significance and instrumental attribution remain provisional pending dependence-aware validation.”
5. “All visit-collapsed results are exploratory and non-confirmatory and cannot replace or overturn the locked primary verdict.”
6. “Photometric gate and 2MASS quality cuts are operational selection criteria; physical gate status, saturation freedom, historical blinding and archive provenance require independent supporting evidence.”