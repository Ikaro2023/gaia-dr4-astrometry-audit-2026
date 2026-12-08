**I would not sign this lock yet.** It is a useful test of angularly coherent photocenter variability, but it does not yet identify convection. Neither geometric preference nor angular-radius scaling uniquely excludes instrumental effects or binaries. No observational protocol is immune to criticism; a defensible lock must specify those limits.

**1. Remaining confounds: yes, they can fake both gates.**

Your premise that nonlinear chromaticity must favor a time-only AL GP is false. Calibration residuals can depend jointly on time, color, field of view, detector configuration and scan direction. They can therefore favor the sky kernel. Gaia’s image calibration explicitly involves color, attitude and geometric calibration. [Gaia mission paper](https://doi.org/10.1051/0004-6361/201629272)

Lock these changes:

- **Make A1-Tight the confirmatory matched arm**, conditional on adequate simulation-based power; otherwise declare the matched analysis underpowered. Freeze matching using standardized distances, deterministic tie-breaking and a published pair list. Require absolute standardized mean differences below **0.10** for each matching covariate; report distributions and overlap, not AUC alone.
- Use **actual gate/window/FoV metadata**, where available, rather than treating nominal magnitude thresholds as observed gate assignments. Freeze an instrument model containing configuration offsets and configuration-by-color terms. Include a prespecified sensitivity restricted to stars whose observations share a stable configuration; define eligibility without residuals or GP scores.
- Include pulsation period, sky position/scanning coverage, crowding and photometric uncertainty in the confounding assessment. A brightness regression cannot repair absent overlap.
- **Calibrate the complete decision rule through injections** at the actual observing times and angles: chromatic-only, configuration-dependent, binary-only and convection alternatives. Preserve time–angle coupling and refit every model. Lock the simulation generator before inspecting outcomes.

Two foundational corrections:

1. Your cohort uses `plx`; therefore “100% photometry and 2MASS only” and “zero astrometry” are inaccurate unless that variable has a non-astrometric provenance. State exactly which historical catalog astrometry was used. Historical-parallax selection can itself select on photocenter-contaminated estimates.
2. **The 2MASS quantity is a radius proxy, not an independently validated Mira radius.** Kervella’s cited 2004 calibration concerns dwarfs/subgiants, with restricted spectral validity; it does not establish applicability to these extreme Miras. Single-epoch phase, dust, extinction, saturation and color clipping require explicit treatment. Verify the exact coefficient source and photometric system before locking. Otherwise call the endpoint **scaling with an IR surface-brightness proxy**, and remove the asserted physical slope range. [Original calibration](https://arxiv.org/abs/astro-ph/0404180)

**2. Modeling traps: substantial, but fixable.**

**Mean fitting is not marginalization.** Substituting ridge-GLS coefficients into a Gaussian likelihood gives a penalized profile objective, not automatically a marginal likelihood. Choose and implement one precise treatment throughout.

For example, integrate nuisance coefficients under proper Gaussian priors. For flat-prior astrometric coefficients, use the corresponding restricted likelihood:

\[
\log L_R=-\tfrac12\left[
y^\top Py+\log|K|+\log|X^\top K^{-1}X|
+(n-p)\log(2\pi)
\right],
\]

\[
P=K^{-1}-K^{-1}X(X^\top K^{-1}X)^{-1}X^\top K^{-1}.
\]

Apply this after incorporating proper-prior nuisance terms into the covariance. Do not compare REML objectives across different fixed-effect spaces as model evidence; compare their held-out predictions.

**Predictive scores must include mean uncertainty.** With flat-prior mean coefficients, the held-out covariance includes

\[
V_* =K_{**}-K_{*T}K_{TT}^{-1}K_{T*}
+H(X_T^\top K_{TT}^{-1}X_T)^{-1}H^\top,
\quad
H=X_*-K_{*T}K_{TT}^{-1}X_T.
\]

Lock **joint held-out block log density**, including measurement noise, rather than an unspecified sum of marginal densities. Hyperparameter plug-in uncertainty remains; integrate it or calibrate its consequences through simulations.

**Long-timescale degeneracy is real.** Sky GPs overlap position/proper motion and can overlap annual parallax over finite sampling. Equal hyperparameter counts do not imply equal flexibility after fitting 5p. Lock:

- identical amplitude/timescale priors and bounds;
- injections containing parallax, proper motion, acceleration and annual instrumental terms;
- a sensitivity fitting common acceleration terms in both competing means;
- reporting of boundary hits, recovered parallax bias and amplitude–timescale uncertainty.

Do not “orthogonalize away” astrometry without acknowledging that this changes the astrophysical signal being tested.

**Shuffle:** your PSD argument is correct. Its inferential interpretation is not: unrestricted permutations destroy Gaia’s time–angle structure and are not an exchangeable null. Keep shuffle as a descriptive stress test. Use scan-preserving simulated nulls for confirmatory calibration.

**Primary A1 endpoint:** yes, use

\[
D_s=\mathrm{LPD}_{\rm SKY,s}-\mathrm{LPD}_{\rm AL,s},
\qquad
\delta_p=D_{\rm near,p}-D_{\rm far,p}.
\]

Keep SKY–M2 as secondary evidence for correlated variability.

Also lock training-only centering/scaling, nuisance-column construction, fold boundaries and rank-deficiency handling. Group observations belonging to the same transit. With 25 transits, your nuisance model can consume most training degrees of freedom.

Finally, define \(k=A^2r_\ell\) explicitly. Then \(\sqrt2 A\) is the RMS two-dimensional displacement for independent isotropic coordinate processes, **not** the AL RMS.

**3. Binaries: a decisive unresolved alternative.**

An orbit scales as \(a_{\rm photocenter}/d\); stellar angular radius scales as \(R/d\). Consequently, **radius scaling and sky geometry together still do not identify convection**. Convection-induced photocenter variability is physically plausible, but that does not make these signatures unique. [AGB photocenter simulations](https://arxiv.org/abs/1808.02548)

Add a common instrumental baseline \(B\) and compare:

\[
B+\mathrm{Kepler},\qquad
B+\mathrm{skyGP},\qquad
B+\mathrm{Kepler}+\mathrm{skyGP}.
\]

The relevant convection-compatible endpoint is the GP’s predictive gain **after allowing orbital motion**. Freeze orbital period/eccentricity priors, search completeness and physical regularization. A vague “mild Thiele–Innes ridge” is insufficient and can artificially handicap binaries.

For every simulation, include long-period orbital arcs and acceleration. If the observing baseline cannot distinguish them from stochastic motion, label the result **unresolved sky motion**.

Lock \(\ell/P_{\rm puls}\) as a secondary diagnostic with explicit predictive distributions. Neither a fitted timescale nor a broad population shift is mechanistic proof. The proposed “10–30% binaries versus >80% convection” discrimination has no established basis in this selected sample; remove those percentages as decision premises.

**4. Exact lock changes required for sign-off**

- **Separate outcomes:** protocol-valid positive, protocol-valid non-detection, and inconclusive/model failure. Failure of an ambitious conjunction does not establish absence of convection.
- Use one confirmatory geometric endpoint, the paired \(\delta_p\) endpoint, and an **all-star hierarchical amplitude-scaling model**. Treat successful conjunction as an intersection–union claim; apply Holm correction to any separately claimed discoveries. Tight/loose arms are overlapping sensitivities, not replications.
- Remove outcome-selected scaling as confirmatory. Remove the arbitrary \(\log(\hat\sigma+0.01)\) OLS endpoint. Propagate amplitude and radius-proxy uncertainty and amplitude boundary mass in the hierarchical model. Partial Spearman is sensitivity evidence, with its residualization and resampling algorithm explicitly frozen.
- Wilcoxon signed-rank does not generally test a median without symmetry assumptions. Specify that assumption or use an exact sign test for directional prevalence; report effect estimates and intervals. Resample stars/pairs, never folds as independent replicates. Address shared sky/calibration dependence through prespecified spatial clustering or simulation.
- Specificity needs uncertainty: for \(k\) exceedances among 61 Cepheids require
  \[
  U_{0.95}^{\rm CP}(k,61)\le0.10.
  \]
  State whether this is a one-sided 95% bound or use the upper endpoint of a two-sided 95% interval. “All two-sided” cannot describe an upper-bound criterion.
- Freeze source lists, exclusions, missing-data rules, model failures, fold eligibility, priors, amplitude/jitter bounds, numerical tolerances and score normalization. Distinguish reproducibility on a pinned environment from cross-platform bitwise identity.
- Before unblinding, run at least **10,000 complete null simulations per prespecified null family**, reporting Monte Carlo uncertainty for the overall false-positive rate, and power curves for physically specified alternatives.

**Sign-off ceiling:** with these amendments, PASS can support “size-associated, sky-coherent stochastic photocenter variability consistent with convection.” Calling it **geometric proof of convection** would remain unjustified.

No local directories or study data were accessed. The requested diary could not be written because this session permits read-only filesystem access.