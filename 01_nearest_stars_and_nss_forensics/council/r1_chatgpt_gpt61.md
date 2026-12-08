**Treat the supplied measurements as empirical inputs, not independently verified results.** Several are strong anomaly candidates; their physical interpretation remains open. In particular, collinearity, cross-catalog disagreement and formal significance do not establish which fitted model is correct.

Only column names supplied in your prompt are verified here. Below, additional quantities are **required schema inputs**, not invented executable column names.

**1. Red-team: the decisive tests**

- **Heavy `PAIR_M1` secondaries: mutual image contamination can imitate Newtonian geometry.** At 0.427″ separation, correlated centroid displacement can generate opposite accelerations aligned with the separation vector. Thus, your four vector checks are not independent confirmations. The unresolved SB2 also makes a single-star primary-mass assumption vulnerable.

  **Decisive test:** jointly refit both components’ epoch astrometry with barycentric motion, the SB2 photocentre contribution, and contamination terms depending on scan angle, separation and flux ratio. Fit unblended transits independently where sufficient coverage exists; otherwise obtain independent resolved astrometry. Compare an instrumental-contamination model against that model plus physical two-body acceleration using withheld-epoch predictive likelihood.

  For physical accelerations and projected separation \(s\), require consistent
  \[
  \frac{|a_{1,\perp}|}{|a_{2,\perp}|}=\frac{M_2}{M_1},
  \qquad
  M_2\geq\frac{|a_{1,\perp}|s^2}{G}.
  \]
  The second expression is a projection-safe lower bound. If the high mass disappears after contamination/SB2 modelling, the compact-object interpretation fails. An optically detected secondary additionally requires an explicit luminous-star/triple alternative.

- **Van Maanen’s Star: non-equivalent, covariant model parameters are the sharpest alternative.** An acceleration in an orbit-plus-jerk solution need not estimate the same quantity as an acceleration from a different time baseline, reference epoch or perspective treatment. A formal 135σ uncertainty can be conditional on a badly identified model.

  **Decisive test:** fit the *same epoch observations* with common reference epoch, acceleration convention and nuisance parameters under: perspective-only; perspective-plus-orbit; perspective-plus-flexible acceleration/jerk. Use full covariance and withheld contiguous time blocks. The required perspective relation is
  \[
  \dot{\boldsymbol\mu}_{\rm persp}
  =-2.0454\times10^{-6}
  \frac{v_r[\mathrm{km\,s^{-1}}]}{d[\mathrm{pc}]}
  \boldsymbol\mu[\mathrm{mas\,yr^{-1}}].
  \]
  Profile the orbital likelihood over \(v_r\), parallax, proper motion and jerk. The 6.238-day signal must survive that profiling and predict withheld observations. A contemporaneous RV signal with the predicted approximately 2.7 km/s amplitude would provide independent confirmation; Gaia-only astrometry cannot substitute for unavailable RV coverage.

- **DACE positive slopes: instrument-era offsets projected onto uneven time sampling.** A positive offset coupled to later observations generates positive slopes across unrelated stars. Zero correlation with `persp_accel_rv` does not test this mechanism. Zero sky-plane acceleration also does not exclude genuine line-of-sight acceleration.

  **Decisive test:** fit the underlying RVs with
  \[
  v_{ik}=\gamma_{\mathrm{instrument,era}(k)}
       +[\beta_i+a_{{\rm secular},i}](t_k-t_0)+\epsilon_{ik},
  \]
  explicitly including instrument-change steps and shared calibration terms. Recalculate the sign asymmetry from corrected \(\beta_i\), with star/instrument-clustered uncertainty and the original selection reproduced.

  Independently compare Gaia epoch-RVS slopes from `RvsEpochSpectrumGoldenSample`, **where those stars have usable coverage**. There is no universally decisive Gaia-only test of a HARPS-era offset: the original DACE epochs and instrument identifiers are necessary.

- **VIM Cepheids: large differences between correlated solutions need not measure parallax bias.** VIM parameters can absorb parallax through scan geometry, pulsation sampling or orbital motion. The covariance of two solutions fitted to substantially the same data matters; a simple quadrature significance can be misleading. A mean over 32 selected objects does not estimate the distance-ladder correction.

  **Decisive test:** compare common-epoch 5p, VIM and VIM-plus-orbit models using withheld-epoch likelihood and injection recovery under the actual scanning pattern. Estimate the covariance of the two parallaxes through joint resampling. For AW Per, require the −177.3 μas difference to persist across independent time/scan-angle partitions with demonstrably calibrated coverage. Then propagate validated corrections through the **actual calibrator-weighted ladder fit**.

- **Missing-RV white dwarfs: PM alignment supports perspective acceleration but does not prove its origin.** Selection on `accel_tan_snr`, shared astrometric systematics and an actual orbit can also contribute. An `rv_astrom` inferred from the same acceleration is not independent validation.

  **Decisive test:** decompose each measured acceleration into parallel and perpendicular components using its full covariance. Fit \(v_r\) freely and test the remaining perpendicular/orbital signal on withheld epochs. Confirmation requires independent kinematic RV information or another independent constraint; white-dwarf spectral line shifts must account for gravitational redshift.

**2. DDRA rules to freeze before the new searches**

Define five primary hypothesis tests below and freeze eligibility, nuisance models, effect thresholds and validation splits before examining new outcomes. Known examples are development cases; confirmation must use untouched objects, epochs or independent measurements.

Use Romano–Wolf FWER \(=0.05\), with a justified null-resampling scheme preserving temporal, spatial and instrument dependence. Include period searches and model selection inside the resampling procedure. For candidate discovery, e-BH is appropriate only with genuinely valid e-values—never \(1/p\).

Failure to reject is **inconclusive** unless the confidence interval excludes the predeclared scientifically meaningful effect. ICP-style invariance is a falsification check, not proof against hidden confounding.

**3. Five larger hypotheses**

1. **A population-dependent Cepheid photocentre bias materially shifts the distance ladder.**

   **Physical claim:** variability, companions and chromatic photocentre motion create a calibration bias correlated with Cepheid period, brightness or environment. This is bigger than individual VIM corrections because a nonzero *ladder-weighted* effect could alter the inferred expansion rate.

   **Data:** `vari_cepheid`, `gaia_source`, `nss_vim_fl`, relevant orbital tables, `LmcSmcMembers`, `M31M33Members`; required inputs are parallax/covariance, pulsation period and light curves, colour, photometry, membership, epoch astrometry and scan information. Treat `tentative_parallax_bias` as an unverified diagnostic until its definition and schema are established.

   **Statistic:** jointly fit period–luminosity–colour relations, photocentre terms, selection and spatial parallax covariance. The primary result is
   \[
   T_H=\Delta\ln H_0
   \]
   from the complete ladder refit. At first order, a calibrator absolute-magnitude change satisfies \(\Delta\ln H_0=(\ln10/5)\Delta M\); a 5% shift corresponds to approximately 0.106 mag. Extragalactic membership samples constrain population behaviour and zero-point structure, not precise individual parallaxes.

   **Falsification:** preregister “material” as at least 3% in \(H_0\). Kill that claim if the simultaneous confidence interval excludes a 3% effect, or if injected photocentre signals cannot be recovered without creating comparable parallax bias. Require transport across independent calibrator subsets.

   **Kervella relevance:** direct connection between Cepheid multiplicity, interferometric companions and the distance scale.

2. **The nearby compact-remnant census contains a previously missed population of dark hierarchical systems.**

   **Physical claim:** some high dynamical masses across different solution methods represent compact remnants or multiple remnants hidden within luminous systems. The advance would be a population with a measured selection function, not a list of large catalog masses.

   **Data:** `nss_masses` using `m1`, `m2`, uncertainties and `flag`; method-labelled selections `ORBITAL_M1`, `ASTROSPECTROSB1_M1`, `PAIR_M1`, `VIMO_M1/M2`; associated orbital/resolved-pair tables, `vari_compact_companion`, photometry, spectra and epoch astrometry. `vari_microlensing` offers an independent channel only where mass information is identifiable: an Einstein radius alone does not determine lens mass.

   **Statistic:** selection-aware hierarchical likelihood comparing ordinary luminous systems—including unresolved triples and blending—with an added compact-remnant population:
   \[
   T_{\rm rem}=2[\log L(\widehat f_{\rm rem})-\log L(f_{\rm rem}=0)].
   \]
   Calibrate the boundary and search procedure by simulation. For individual candidates, combine a robust dynamical lower bound with an upper bound on companion luminosity.

   **Falsification:** no population claim if luminous-system simulations reproduce the excess, or if it disappears under epoch refitting and realistic primary-mass uncertainties. Agreement between catalog products sharing the same observations does not count as independent replication.

   **Kervella relevance:** PMa, resolved dynamics and interferometry can distinguish dark mass from luminous multiplicity.

3. **Clean wide binaries exhibit a reproducible low-acceleration departure from Newtonian dynamics.**

   **Physical claim:** a velocity excess emerges near \(g\sim10^{-10}\,\mathrm{m\,s^{-2}}\) after accounting for multiplicity, contamination, tides and selection. This would test gravity directly.

   **Data:** `gaia_source` positions, parallaxes, proper motions, photometry and full covariance; `all_source_rvs`; all relevant `nss_*` exclusions; `spurious_signal`; epoch information where available. Non-detection by NSS is not a completeness guarantee against hidden companions.

   **Statistic:** forward-model
   \[
   u=\frac{v_{\perp,\rm rel}}{\sqrt{GM/s}},
   \qquad g_{N,\perp}=GM/s^2,
   \]
   with Newtonian orbital populations, unresolved companions, chance alignments, mass uncertainty and the survey selection function. Test a preregistered low-acceleration modification through a likelihood ratio. For an isolated, bound Newtonian pair, \(u^2<2\); violations alone also admit unbound contaminants.

   **Falsification:** kill the specified gravity model if its predicted distribution is excluded. Kill an apparent discovery if its excess also appears in matched high-acceleration controls, depends on scan geometry, or vanishes under allowed multiplicity contamination. Shuffle pairs within matched sky/distance/kinematic cells as a contamination diagnostic.

   **Kervella relevance:** long-baseline PMa and companion vetting address the dominant astrophysical confounder.

4. **White dwarfs retain a detectable population of massive planetary companions after stellar evolution.**

   **Physical claim:** a population survives or forms after the giant phases, with a distribution incompatible with a preregistered post-main-sequence evolution model.

   **Data:** `NssOrbitalAlternativeValidationCriteriaK1A0` using the supplied `white_dwarf_candidate` flag; `GaiaExoplanetCandidates`; `nss_multiple_orbits`, `nss_masses`, `NearestStarsDynamics`; usable epoch astrometry and RVS. Required inputs include period, eccentricity, inclination, astrometric semimajor axis and covariance.

   **Statistic:** compare perspective-plus-systematics against perspective-plus-orbit through withheld-data predictive likelihood, profiling over kinematic RV. At population level, fit occurrence versus companion mass and orbital separation with injection-derived completeness. Include scan-law aliases and the full period search in the null calibration.

   **Falsification:** reject individual signals that disappear when perspective motion is freed or fail epoch validation. Reject the claimed population excess if its simultaneous interval excludes the preregistered occurrence enhancement. Van Maanen’s Star remains a development case.

   **Kervella relevance:** directly connects the nearest-white-dwarf dynamics problem to planetary survival and RV/interferometric follow-up.

5. **AGB convection produces measurable photocentre dynamics that explain a substantial class of apparent companions.**

   **Physical claim:** large convective structures create stochastic, wavelength-dependent photocentre motion with predictable physical scales and timescales. Establishing that scaling would constrain convection and revise companion demographics.

   **Data:** `vari_long_period_variable`, `nss_vim_fl`, relevant orbital tables, `EpochAstrometryGoldenSample`, `XpEpochSpectrumGoldenSample` and epoch photometry, restricted to demonstrated usable overlap.

   **Statistic:** compare a physical stochastic-photocentre model against orbital, VIM and instrumental-chromaticity models. Test whether astrometric residuals follow a sky-fixed stochastic displacement projected through scan angle, with reproducible lagged dependence on flux/colour. The primary statistic is withheld-data predictive improvement; physical photocentre scale is \(\ell_{\rm ph}=d\,\sigma_\theta\).

   **Falsification:** kill the convection interpretation if matched instrumental controls reproduce the effect, if it follows scan geometry rather than stellar variability, or if its inferred scale/timescale fails transport across prespecified stellar subsets. Circular time shifts and scan-matched control stars provide null tests.

   **Kervella relevance:** directly tests VIM-plus-convection modelling and identifies targets where resolved interferometry can validate the inferred structures.

**Priority tonight:** validate the common-epoch Van Maanen model comparison and blending-aware pair fits first; then launch the five frozen population screens. Tonight can deliver strong falsifications and independently testable candidates. Paradigm-level claims require calibrated selection, untouched validation and, for key systems, independent observations.

*No persistent diary was written because your execution constraint prohibited tools and file access.*