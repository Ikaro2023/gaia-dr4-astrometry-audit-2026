**The dossier does not support promotion of any complete research track to `QUALIFIED`.** Several headline conclusions fail because the implemented selection differs from the declared selection, the likelihood changes its dataset during optimization, or the physical observable is computed incorrectly.

I inspected the relevant scripts, saved Parquet tables and JSON summaries, performed independent read-only numerical checks, and consulted primary Gaia documentation. I did not consult another referee’s conclusions. This is a code-and-artifact audit, not a fresh download and reproduction of the entire program. The workspace is read-only, so I could not save the requested project diary or modify the DDRA ledger.

## 1. P0 findings — fatal to the stated claims

### P0-1 — Track 3: the advertised “clean” sample does not implement its stated cuts

The `03e` and `03f` masks reconstruct the reported **2,484 pairs**, but omit both the previously computed RVS variability veto and the declared `e_dRV < 2 km/s` requirement.

My recomputation from the saved candidate table gives:

| Selection | Total pairs | Control pairs | Wide pairs | Raw median ratio |
|---|---:|---:|---:|---:|
| Published `03e/03f` selection | 2,484 | 1,087 | 463 | 1.1187 |
| Apply existing RVS variability veto | 907 | 393 | 170 | 1.3637 |
| Apply `e_dRV < 2` | 1,100 | 487 | 206 | 1.1472 |
| Apply both | **639** | **308** | **108** | **1.3702** |

Specifically:

- **1,577/2,484** violate the pipeline’s own `rvs_var1 | rvs_var2` veto.
- **1,384/2,484** have `e_dRV >= 2 km/s`.

These flags do not prove that all 1,577 systems are binaries. They prove that the claimed veto was not applied.

The changed ratio is **not a new MOND detection**. It demonstrates that the published gravity conclusion is unstable to implementing the stated selection.

**Required correction:** freeze an executable selection specification; regenerate every ratio, matching analysis, simulation and likelihood from that selection; investigate the unexpectedly large RVS rejection rate before interpreting either retained sample.

Evidence: [03e selection](/C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/03e_wide_binary_banik_likelihood_and_redteam.py:49), [03f selection](/C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/03f_exact_profile_likelihood_wb.py:25).

### P0-2 — Track 3: the “exact profile likelihood” compares different observations at different parameter values

Both likelihood implementations contain:

```python
vs = v_list[k] * sc
vs = vs[vs < 2.5]
```

Thus increasing `m_scale` removes observations from the likelihood. High-velocity points can disappear instead of receiving an appropriately small probability.

The added `+log(sc)` Jacobian does not repair this. A valid likelihood must retain the observed dataset and model the original selection, including its normalization under each parameter value. Templates already truncated at 2.5 cannot simply be rescaled and used to discard inconvenient data.

A check using the stored velocity normalization shows six observations crossing the cutoff around the reported scale factors; the likelihood itself uses recalibrated velocities, so its exact deletion ledger must also be produced.

Consequently, neither the global likelihood differences nor the low-mass **“3.04 sigma against MOND”** are admissible.

Separately, \(\sqrt{2|\Delta\log L|}\) is not automatically a Gaussian significance for two fixed competing gravity hypotheses with profiled nuisance parameters, boundaries and simulation-derived densities.

**Required correction:** retain fixed observation identities, rebuild selection-normalized densities, verify likelihood continuity, and calibrate the likelihood-ratio distribution with complete simulated experiments.

Evidence: [global likelihood](/C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/03f_exact_profile_likelihood_wb.py:165), [mass-split likelihood](/C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/03f_exact_profile_likelihood_wb.py:201).

### P0-3 — Track 5C: the annual-parallax displacement has the opposite geometric sign

The code defines an Earth-position vector and then adds its **positive tangent-plane projection** to the lens-minus-source separation:

\[
\Delta\alpha^*_{\rm code}
=\varpi_{\rm rel}(-X\sin\alpha+Y\cos\alpha).
\]

For a barycentric source direction, the apparent displacement from observer position \(\mathbf R\) is the **negative** tangent projection of \(\mathbf R\). With the code’s Earth-vector definition, the relative-parallax contribution therefore has the opposite sign.

This is not a negligible approximation. Nearby lenses have parallaxes of hundreds of milliarcseconds, while the flagship impact parameters can be only a few milliarcseconds.

The claimed recovery of the LAWD 37 event is also not a successful timing validation: the dossier gives **2020.06**, whereas the observed event occurred in **November 2019**. The background source identity and trajectory must be reproduced, not merely a roughly similar deflection. [McGill et al., primary study](https://arxiv.org/abs/2206.01814).

**Required correction:** validate apparent-position propagation against an independent astrometric implementation, using documented coordinate and observer conventions; then recompute the entire event list.

Evidence: [parallax calculation](/C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/05c_fast_spatial_microlensing.py:128).

### P0-4 — Track 5C: the flagship deflection is a major-image displacement, not the unresolved image-centroid shift

The implemented quantity is

\[
\delta_+=\frac{\sqrt{u^2+4}-u}{2}\theta_E.
\]

For unresolved images with a dark lens, the centroid displacement is instead

\[
\delta_{\rm cent}=\frac{u}{u^2+2}\theta_E.
\]

For the saved vB 10 event:

| Quantity | Value |
|---|---:|
| \(\theta_E\) | 12.214 mas |
| \(u_{\min}\) | 0.173 |
| Reported major-image displacement | **11.205 mas** |
| Dark-lens centroid displacement at closest approach | **1.039 mas** |
| Maximum possible dark-lens centroid displacement | **4.318 mas** |

Thus the quoted **11.2 mas** cannot be presented as the unresolved centroid signal. A resolved major-image measurement is a different observing regime and requires an explicit instrument model. Luminous-lens blending requires further treatment. [Gaia microlensing documentation](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu7var/sec_cu7var_ml/ssec_cu7var_ml_intro.html), [luminous-lens prediction formalism](https://doi.org/10.1051/0004-6361/201117663).

**Required correction:** specify the measured observable for each instrument, compute its full time dependence, and regenerate amplitudes and rankings.

### P0-5 — Track 5C: brown-dwarf masses are silently increased, and the census is mathematically incomplete

The Einstein-radius calculation uses:

```python
max(0.05, mL)
```

The saved Luhman 16A mass is **0.03379 \(M_\odot\)**, but its deflection was computed using **0.05 \(M_\odot\)**. Several other brown dwarfs are affected. At the existing geometry alone, correcting this mass would reduce the approximately 1.52 mas major-image displacement to about 1.03 mas. That is not a corrected prediction, because the trajectory also needs rebuilding.

The fixed `b_lin <= 5"` prefilter independently defeats the “complete ≥30 μas” claim. In the weak regime,

\[
b_{\max}\simeq\theta_E^2/\delta_{\min}.
\]

For LAWD 37, \(\theta_E\simeq30.4\) mas implies a 30 μas reach of approximately **31 arcseconds**, far beyond five arcseconds.

Furthermore, the foreground cone is constructed around the lens trajectory without a demonstrated bound on background-source proper motions, and failed queries return empty event lists.

**Required correction:** remove the mass floor; derive source-search envelopes from the signal threshold and trajectory uncertainty; distinguish query failure from a completed null search; use orbital propagation for binary lenses such as Luhman 16.

Evidence: [search and mass calculation](/C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/05c_fast_spatial_microlensing.py:74).

### P0-6 — Track 5B: small acceleration-derived lower masses do not exclude massive companions

The calculation

\[
M_{2,\min}(r)=a_\perp r^2/G
\]

provides a conditional **lower bound**, assuming an instantaneous physical separation. Finding small lower bounds does not establish small upper bounds.

A massive companion can have a small projected acceleration; orbital phase, orientation and finite-baseline fitting also matter. Moreover, the script first selects significant accelerators. It does not derive non-detection limits for the full eligible population.

Therefore the claimed clean null on dormant NS/BH companions at 5–20 AU does not follow.

**Required correction:** inject companions across mass, semimajor axis, eccentricity, phase and orientation into the actual observing baselines; recover them through the complete fitting and selection pipeline; report completeness and an occurrence-rate limit.

### P0-7 — Track 6C: the physical convection law is inferred from an unvalidated noise-to-photocentre conversion and a truncated sample

The analysis treats

\[
\sqrt{\mathrm{AEN}^2-\mathrm{floor}^2}
\]

as a calibrated physical photocentre RMS. Gaia DR4’s published AEN is a **rescaled goodness-of-fit statistic**. Its interpretation as physical displacement is not established by subtracting a median control statistic in quadrature. The original epoch-level excess-noise term and published rescaled AEN are distinct quantities. [Gaia DR4 error-model documentation](https://gea.esac.esa.int/archive/documentation/GDR4/Data_processing/chap_cu3ast/sec_cu3ast_intro/ssec_cu3ast_errormodel.html).

Three additional defects directly affect the headline:

1. The actual selection includes **`sigma_theta_mas > 0.05`**, omitted from the dossier’s principal selection description. This removes **104 otherwise eligible objects**. The slope and ratio describe a response-truncated population.
2. **136/277 objects have missing variability amplitudes**, but `fillna(0)` classifies them as SRVs. More than half the purported sample lacks the variable used for the Mira/SRV split.
3. `Hp_proxy = T*R**2` omits mass. A pressure scale height scales approximately as \(TR^2/M\), with additional atmospheric assumptions.

The **5.50% physical ratio**, Mira/SRV comparison and pressure-scale-height interpretation require recomputation. Agreement with a theoretical interval is not validation of the measurement conversion.

**Required correction:** calibrate the AEN response using epoch simulations or direct residual modelling; retain censored/non-detected objects in the likelihood; separate missing amplitudes; use independently calibrated radii and an actual pressure-height model.

Evidence: [selection and classifications](/C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/06d_finish_mira_convection.py:107).

### P0-8 — Track 6A: non-significant correlations do not establish absence of activity contamination

The conclusion that accelerating candidates “are NOT driven” by magnetic activity is unsupported.

With \(N=56\), \(\rho=0.101\) permits a broad range of population correlations; a rough Fisher interval is approximately **−0.17 to +0.35**. This is not an equivalence result. Only 16/62 accelerating candidates have detected rotation modulation, so the proposed control does not characterize most candidates.

Failure to reject anisotropy also does not establish isotropy, much less distinguish orbital motion from activity.

**Required correction:** retract the causal exclusion; estimate sensitivity to scientifically relevant activity effects and conduct candidate-level temporal/chromatic tests.

### P0-9 — Track 6B: the outlier parser fails, invalidating the “all non-outlier” sample

The TeX represents the two possible outliers as:

```text
$^*$$^*$
```

The parser searches for a contiguous `"**"`. It therefore sets **zero** `flag_outlier_r21` values.

Consequently, “all 74 non-outlier” includes **S Vul and SV Vul**, which the source table explicitly marks as possible outliers.

Reapplying the intended exclusion while preserving the program’s fitting assumptions gives:

| Sample | Reported H₀ | Parser-corrected H₀ |
|---|---:|---:|
| All non-outliers | 73.704, N=74 | **73.870, N=72** |
| Clean group | 74.165, N=41 | **74.477, N=39** |
| Flagged group | 73.083, N=33 | **73.083, N=33** |

The core N=65 membership is unaffected by this particular defect because those two objects were already excluded through the unreliable-parallax flag.

**Required correction:** repair TeX footnote parsing, explicitly enumerate exclusions, and regenerate every sample-dependent comparison.

Evidence: [faulty parser](/C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/06b_shoes_h0_and_mira_convection_fast.py:47).

### P0-10 — Track 4B: “AGB-forbidden” is not a valid general rejection criterion

A short present-day orbit excludes a particular **undisturbed adiabatic-survival history**. It does not exclude migration, scattering, common-envelope evolution or later formation. WD 1856 provides an explicit short-period counterexample to the categorical argument. [Discovery paper](https://arxiv.org/abs/2009.07282).

The proposed flagship also fails the dossier’s simplistic survival argument. Its own parameters imply

\[
q_{\rm initial}\simeq a_{\rm initial}(1-e)
\simeq0.845(1-0.690)\simeq0.262\ {\rm AU}.
\]

Calling this a surviving first-generation post-AGB planet while rejecting other objects through engulfment arguments is inconsistent.

**Required correction:** separate astrometric credibility from evolutionary-history plausibility. Remove hard “physically forbidden” verdicts unless a specific evolutionary hypothesis is stated and tested.

## 2. P1 findings — major methodological defects

### P1-1 — Track 2: the benchmark is internal reconstruction, not independent accuracy or coverage validation

The fitted epochs and catalogue estimates derive from overlapping Gaia observations and calibrations. Their errors are correlated:

\[
\operatorname{Var}(\hat\varpi_{\rm fit}-\hat\varpi_{\rm cat})
=V_{\rm fit}+V_{\rm cat}-2\,\operatorname{Cov}.
\]

The script divides the difference by the catalogue error alone. Consequently, “100/100 within one sigma” does not validate uncertainty coverage. It mainly demonstrates close reconstruction of selected catalogue solutions.

“Unbiased” is also inaccurate: shard-size selection, the first 700 source IDs, low-RUWE filtering and `.head(100)` do not constitute a randomized sky benchmark.

**Remediation:** rename the result an internal reconstruction benchmark; assess absolute coverage with known-truth injections or independent references; stratify by magnitude, colour, sky position, transit count and scan geometry.

### P1-2 — Track 2: both model classes are misidentified

The initial clean-star filter uses `astrometric_params == 5`. Gaia encodes this as a bitmask: the standard five-parameter code is **31**. The fallback removes that restriction, so the reported control-class identity is not enforced. [Gaia source datamodel](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_main_source_catalogue/ssec_dm_gaia_source.html).

`JerkColour` is a **ten-parameter model**, including jerk and chromaticity—not a seven-parameter acceleration solution. The script fits nine polynomial astrometric parameters and omits the colour term. High acceleration correlations cannot validate an incorrectly specified full model. [Official NSS model definitions](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4nss/sec_cu4nss_astrobin/ssec_cu4nss_astrobin_models.html).

**Remediation:** enforce and save true model classes, reproduce chromaticity and parameter conventions, and compare complete parameter vectors and covariance matrices.

### P1-3 — Tracks 2/4B: catalogue-derived excess noise can obscure the signal under investigation

The transit engine adds AGIS source excess noise to every transit error. Its grouping, within-transit covariance and independence assumptions are not validated by catalogue agreement.

For alternative orbital models, retaining excess noise estimated under a simpler source model can absorb the orbital signal being tested. Gaia explicitly instructs users to omit or re-estimate that term for an alternative model. [Epoch-noise prescription](https://gea.esac.esa.int/archive/documentation/GDR4/Data_processing/chap_cu3ast/sec_cu3ast_intro/ssec_cu3ast_errormodel.html).

The van Maanen BIC comparison therefore supports, at most, preference between the tested models under the chosen noise assumptions. It does not refute every possible companion.

AW Per’s split-half agreement likewise does not uniquely establish orbital curvature as the cause of the parallax shift. That needs the covariance of the model differences and competing chromatic/VIM explanations.

### P1-4 — Track 3: the matching is with replacement, and its uncertainty ignores reuse

The reported 463 matches contain only **345 distinct controls**; some controls are reused five times. Their reuse weights give a Kish effective count of approximately **264**.

The code bootstraps the duplicated rows as independent observations. It also reports an ordinary Mann–Whitney p-value despite the induced dependence.

Mean balance on the five selected covariates is close; that does not repair the uncertainty calculation. The largest standardized matching distance is approximately **2.84**, and no caliper is enforced.

**Remediation:** report matching with replacement honestly; bootstrap original systems and redo matching inside every replicate; examine overlap, tails and unmatched covariates; use calipers or a documented alternative estimand.

Evidence: [matching implementation](/C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/03e_wide_binary_banik_likelihood_and_redteam.py:89).

### P1-5 — Track 3: the simulator is an approximate velocity-rescaling model, not an exact QUMOND calculation

The code generates Newtonian Keplerian configurations, applies an interpolated scalar speed boost, adopts fixed separation-dependent eccentricity distributions, and uses a simplified triple-kick population.

It does not demonstrate:

- Correct QUMOND/EFE orbital phase-space distributions and directional dependence.
- Triple survival through the actual RUWE, CMD, RVS and finite-baseline astrometric cuts.
- Correct two-dimensional velocity-error convolution: one propagated scalar error is applied independently to both velocity coordinates.
- Sensitivity to eccentricity assumptions, interpolation function, external-field definition or template smoothing.

The alleged “exact KDE” is actually a Gaussian-smoothed histogram with interpolation. A small starting grid plus one Nelder–Mead run does not guarantee a global optimum.

**Remediation:** benchmark against a validated orbital simulator, validate the complete selection response, and establish numerical/template convergence before interpreting \(\Delta\log L\).

### P1-6 — Track 3: “isolated,” “empirical masses” and “reverse-sign kill-test” overstate what was established

The isolation procedure is degree-one selection in an already filtered candidate graph. It does not implement the stated complete third-neighbour exclusion. Faint or RV-missing tertiary stars are absent from that graph.

The NSD masses used for calibration are largely derived from mass–luminosity relations, including Mann and Pecaut–Mamajek prescriptions. They are not 197 independent dynamical masses. Agreement after fitting the same sample is in-sample agreement. [NSD parameter provenance](https://arxiv.org/html/2612.03619v1#S2.SS2).

The high-minus-low mass ratio difference is approximately

\[
(1.5348-1.0324)/\sqrt{0.2089^2+0.0711^2}\simeq2.28,
\]

before accounting for threshold exploration. That is not a decisive identification of triples. The low-mass interval also permits a material boost.

Projected \(GM/s^2\) is not the true internal acceleration; values near \(a_0\) are not an asymptotically deep isolated-MOND regime.

### P1-7 — Track 3: Proxima’s bound status does not discriminate gravity theories

A velocity below Newtonian escape speed is compatible with both Newton and stronger binding. Without acceleration or an independently constrained orbital phase-space distribution, this is a binding-consistency calculation.

The Galactic-speed comparison uses quantities derived from the same underlying RV. It can check an internal convention, but is not independent RV validation.

Zero unbound draws out of 20,000 is a conditional Monte Carlo result, not exact certainty. Its approximate 95% upper limit on the simulated unbound fraction is \(3/N\simeq1.5\times10^{-4}\), before omitted systematics.

**Remediation:** retain a conditional Newtonian-binding statement; remove gravity-discrimination language; propagate full covariance and RV zero-point uncertainty.

### P1-8 — Track 4A: the claimed sigma values are calculated with the wrong null-test conversion

The final script labels

\[
\sqrt{\sum_i(y_i/\sigma_i)^2}
\]

as Gaussian significance. That is not the Gaussian significance of a multi-observation null test.

Using the final hard-coded measurements:

| Sample | Reported significance | Omnibus χ² null, equivalent two-sided Gaussian Z | \(\sqrt{2\Delta\log L}\) using the script’s likelihood |
|---|---:|---:|---:|
| Four DA objects | 5.23σ | **4.31σ** | **3.94** |
| All five objects | 11.01σ | **10.21σ** | **10.45** |

These are different tests. The last column still requires its own reference-distribution justification.

More seriously, **\(p_{\rm GR}=0.017–0.021\)** indicates inadequate fit under the stated uncertainties. A slope compatible with one does not erase the residual inconsistency.

**Remediation:** choose and state the actual hypothesis test; fit intrinsic scatter or explicit systematics where justified; report goodness of fit separately from slope compatibility.

Evidence: [significance calculation](/C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/06c_polish_mira_shoes_and_checks.py:276).

### P1-9 — Track 4A: the high-precision result depends heavily on a pressure-sensitive DZ measurement

Adding van Maanen changes the slope uncertainty from **0.293 to 0.117**. The DZ spectrum supplies much of the apparent precision, while its pressure-shift caveat is not represented by a quantitatively bounded nuisance term.

The sample also includes a suspected double degenerate and a magnetic DAP. These are not interchangeable clean spectroscopic standards.

GF21 mass/radius predictions carry atmospheric, evolutionary and potentially shared-parallax dependencies. This is a model-dependent redshift consistency study, not a clean fundamental test of GR.

**Remediation:** fit pressure shifts, spectroscopic offsets and multiplicity alternatives; use independent mass/radius information where available; show leave-one-out influence.

### P1-10 — Track 4B: the saved census does not reproduce the dossier’s claimed census

The saved forensic table contains **16 rows: 15 HRD-selected WDs and Kepler-1541**. It does not contain the claimed added Stein 2051 B row.

The HRD selection also requires a usable `gaia_source` parallax. DR4 has documented missing NSS parallaxes in that table, including `OrbitalPoorlyConstrained` solutions; supplementary NSS products also exist. These must be recovered before claiming completeness. [Official consolidation limitations](https://gea.esac.esa.int/archive/documentation/GDR4/Catalogue_consolidation/chap_cu9cva/sec_cu9cva_coin/ssec_cu9cva_coin_issues.html).

A nearby comoving companion, proximity to an alias period or large GOF is a reason for scrutiny—not proof that a particular orbital solution is false.

**Remediation:** publish a reconciled source-and-solution ledger, recover missing astrometry, include supplementary tables, and distinguish catalogued candidates from confirmed planets.

### P1-11 — Track 4B: “exact mass” means an exact conditional calculation, not an exact physical mass

The cubic solution assumes negligible companion light and an adopted WD mass. The default \(0.65\,M_\odot\) is a population prescription with substantial uncertainty, not a measured mass for every target. [Gaia WD mass prescription](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4nss/sec_cu4nss_masses/ssec_cu4nss_masses_m1.html#SSS3).

Joint uncertainties and correlations in parallax, Thiele–Innes parameters, period and eccentricity are absent from the quoted point estimates.

**Remediation:** sample the joint orbital covariance and WD-mass posterior; fit luminous-companion alternatives; obtain SED, spectroscopy and independent astrometric checks.

### P1-12 — Track 5A/5e/5f: the flux-ratio interpretation is too broad, and the “sigma excess” is not calibrated

`ORBITAL_M1` does not universally mean “flux ratio fixed to zero.” Gaia tests flux ratios; a scalar `m2` is provided when the accepted upper and lower flux ratios coincide. The two highlighted candidates have `fluxratio_upper=0`, but that is a property of those selected solutions. [Official mass datamodel](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_non--single_stars/ssec_dm_nss_masses.html).

Allowing a companion all observed light is a useful stress test. It does not independently validate the orbit, primary mass, extinction, multiplicity architecture or compact-object identity.

The statistic

\[
X=(m_2-M_{\rm ceiling})/(m_2-m_{2,16\%})
\]

ignores uncertainty and covariance in the ceiling, treats an asymmetric posterior interval as a Gaussian standard deviation, and is applied after extensive selection.

The code also converts missing phase coverage into a perfect pass:

```python
largest_gap_in_phase.fillna(0.0)
```

Both highlighted candidates have missing phase-gap and bootstrap-probability values.

**Remediation:** keep both as conditional candidates; model joint uncertainties and luminous alternatives; treat missing quality diagnostics as unknown; calibrate the full search’s false-positive rate.

Evidence: [candidate statistic and missing-value handling](/C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/05f_dark_gems_and_microlens_killtests.py:99).

### P1-13 — Track 5A: the alias p-value has the wrong scientific null

The binomial arithmetic reproduces \(4.70\times10^{-5}\), **conditional on a log-uniform period distribution**. That is not an adequate catalogue-selection null.

Astrometric detectability, mass selection, scan law, orbital fitting and quality cuts all affect period distributions. Confirmed BHs over a different period and primary-star distribution are not matched controls.

“11/11 recall” is restricted to the eligible BH subset; it does not measure overall completeness or false-positive rate. Absence from the BH table does not establish literature novelty.

**Remediation:** use period-, sky-, magnitude-, mass- and solution-matched controls; inject through the catalogue-selection pipeline; account for examined windows and thresholds.

### P1-14 — Track 5C: excess AEN rejects a lensing-only explanation, but does not identify PSF halos uniquely

AEN exceeding predicted deflection indicates that lensing alone cannot explain the catalogue noise, conditional on a correct prediction. It does not distinguish PSF contamination from unresolved binaries, erroneous astrometry or other systematics.

The “8.9×” median is also calculated only among positive-AEN retroactive rows. Future-event controls need matching for present-day lens separation, contrast, background magnitude, sky density and scan coverage.

**Remediation:** retain “catalogue noise is not attributable to lensing alone”; test the contamination mechanism using matched controls and epoch/image diagnostics.

### P1-15 — Track 6B: the H₀ uncertainties are conditional anchor errors, not complete cosmological uncertainties

The fit fixes the period and metallicity slopes, intrinsic scatter and extragalactic conversion. It omits residual parallax-bias uncertainty, spatial covariance, photometric calibration uncertainty and downstream ladder uncertainty.

The quoted reduced χ² values—1.55, 2.61 and 3.51—also contradict the simple stated error model. Even a crude scatter rescaling changes 0.37 to approximately **0.46**, without addressing correlated systematics.

The sign `parallax - tentative_parallax_bias` is correct. A 500-QSO check does not validate correction accuracy for bright, variable Cepheids. Missing bias is silently replaced with zero for RW Cam. The fitted objective also omits the log-variance term despite parameter-dependent variance.

**Remediation:** describe the numbers as conditional implied H₀ values; fit zero-point and scatter nuisance parameters with covariance; propagate ladder uncertainties; handle missing correction explicitly.

### P1-16 — Tracks 6B/6C: the reported “ICP” tests do not establish causal invariance

Clean versus flagged Cepheids are not randomized or demonstrably exchangeable. Detection probability depends on magnitude, period, colour, distance, scan coverage and companion properties.

For the giants,

\[
\theta_R\propto
10^{-0.2G+0.2A_G-0.2BC_G}T_{\rm eff}^{-2}.
\]

Distance cancellation is real, but the angular radius is constructed from the same photometric variables used as regression controls. Its partial coefficient requires collinearity, measurement-error and calibration analysis.

Finally, \(\beta_d=0.019\pm0.143\) is not “exact zero.” Its approximate 95% interval is **−0.26 to +0.30**.

**Remediation:** use descriptive subgroup/regression terminology; specify an equivalence margin; test robustness with independent angular diameters and properly matched environments.

## 3. P2 findings — documentation and precision

1. **Track 5 alias counts:** the strict disjoint counts are **3 near 63 d, 7 near 91.3 d, 4 near 126 d, zero near 182.6 d**, totaling 14. The stated nine near 91.3 d uses a wider window and should not be mixed with strict-window totals.

2. **Track 3 naming:** three base pixels cover one quarter of geometric sky area. That does not establish an unbiased population sample. “Full-sky,” “quadrants” and global contiguity should be corrected.

3. **Track 5C era labels:** two saved events at **2014.3206** and **2014.4304** are labelled `DR5_2020_2025`. The conditional assigns pre-DR4 dates to DR5.

4. **Artifact versioning:** `step4a_definitive_isolated_wd_gr.parquet` still contains the obsolete **2 km/s** Wolf 489 error. The “definitive” WD JSON also contains earlier fit results. Superseded products need explicit version labels and dependency manifests.

5. **Statistical language:** distinguish descriptive ratios, local p-values, calibrated detection significance, confidence levels and posterior probabilities. “Pure Newton,” “exact,” “100% bound,” and “physically forbidden” exceed the demonstrated claims.

## 4. Track-by-track verdicts

Verdicts apply to the claims as currently presented.

| Track | Verdict | Exact required remediation |
|---|---|---|
| **2** | **PROVISIONAL / NARROW** | Retain internal catalogue reconstruction only. Correct parameter-class identification; reproduce chromatic terms; validate uncertainties independently; complete orbital injection recovery and locked `PAIR_M1` holdout. |
| **3** | **RETRACT / FAIL** | Withdraw gravity preference and “paradox resolved.” Rebuild the declared clean sample, fixed-dataset likelihood, matching uncertainty and selection-aware gravity/triple simulations. Retain Proxima only as conditional binding consistency. |
| **4A** | **PROVISIONAL / NARROW** | Retain a model-dependent redshift consistency study. Correct null significance, quantify atmospheric/RV systematics and residual scatter, and reconcile final artifacts. |
| **4B** | **PROVISIONAL / NARROW** | Retain an unconfirmed candidate shortlist. Reconcile census membership; recover missing NSS astrometry; remove categorical evolutionary vetoes; propagate orbital/WD-mass uncertainty; test luminous companions. |
| **5A/5e/5f** | **PROVISIONAL / NARROW** | Retain conditional compact-companion candidates and an exploratory alias concentration. Replace Gaussian-excess claims, missing-value quality passes and log-uniform discovery significance with calibrated tests. |
| **5B/5C** | **RETRACT / FAIL** | Withdraw the NS/BH exclusion and complete microlensing catalogue. Establish companion completeness; fix parallax sign, observable, brown-dwarf mass floor, search radius and orbital propagation; recompute predictions with covariance. |
| **6A** | **RETRACT / FAIL** | Retract activity exclusion. Retain only the selected-sample non-detection; perform equivalence/power analysis and candidate-level activity tests. |
| **6B** | **PROVISIONAL / NARROW** | Repair outlier flags; regenerate subgroup fits; label H₀ as conditional; include residual zero-point, covariance, scatter and ladder uncertainty. |
| **6C** | **RETRACT / FAIL** | Withdraw the physical convection/pressure-height law and current Mira/SRV comparison. Calibrate AEN response, model truncation, preserve missing amplitudes and validate radii independently. |

**No complete track earns `VALIDATED`.**

## 5. DDRA governance recommendation

### Eligible for narrowly scoped `QUALIFIED` records

Only discrete, verifiable corrections should qualify:

| Record | Permitted claim |
|---|---|
| **Scan-angle unit correction** | Explicit degree conversion repairs the identified unit-handling defect for the documented epoch product. It does not qualify the orbital detector. |
| **`nss_masses.flag` interpretation** | `G` denotes a goodness-of-fit warning; null denotes absence of these listed warnings, not guaranteed astrophysical validity. |
| **Parallax-bias subtraction convention** | Corrected parallax uses `parallax - tentative_parallax_bias`; this does not qualify bright-star correction accuracy. |
| **Documented SPY RV/error provenance** | The identified catalogue entries replace incorrect adopted values; regenerate dependent artifacts before marking implementation complete. |
| **Audit failure records** | The sample-mask omissions, changing-dataset likelihood, parallax-sign error, mass floor and parser defects can be recorded as verified implementation findings. |

These are schema, provenance and implementation facts—not validated scientific discoveries.

### Keep `PROVISIONAL`

- `gaia_dr4_kepler_closure_and_epoch_veto_v1`, including its orbital-detection and `PAIR_M1` claims.
- The WD gravitational-redshift analysis.
- Gaia-ASOI-02222 and all other WD companion candidates.
- Both M-dwarf compact-remnant candidates.
- The alias-concentration hypothesis.
- Conditional Cepheid anchor fits.
- Any corrected microlensing predictions until independent trajectory checks pass.

### Record new `DEAD-END` entries for the specific failed approaches

1. **Gravity inference using a parameter-dependent observation list.**
2. **The current 2,484-pair sample described as implementing the complete declared veto.**
3. **Using small acceleration-derived lower masses to exclude massive companions.**
4. **The present microlensing catalogue implementation and its completeness claim.**
5. **Using catalogue RUWE/AEN excess as a direct retroactive lensing detection.**
6. **Categorical rejection of WD planets from present-day short periods.**
7. **Using non-significant activity correlations to exclude activity contamination.**
8. **The present thresholded-AEN convection law and missing-amplitude SRV classification.**

Do not mark MOND, WD planets, compact remnants, magnetic effects or convection themselves `DEAD-END`. The failed records must identify the tested implementation and inference.

Every ledger entry should reference immutable input identities, executable selection, code version, artifact hashes, exclusions, known failures and a precise claim ceiling. The current program contains enough contradictory “final” products that promotion without that provenance would institutionalize the errors.