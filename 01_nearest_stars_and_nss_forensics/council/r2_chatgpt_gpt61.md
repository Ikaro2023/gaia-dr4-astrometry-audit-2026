**The dossier contains useful anomaly leads, but its strongest conclusions are not ready for DDRA QUALIFIED promotion or scientific communication as established results.** Several central problems are invalid inference, rather than merely missing documentation: non-rejection is treated as confirmation, projected accelerations are misinterpreted, observational cuts are treated as causal decomposition, and the statistical firewall lacks the conditions needed for its advertised guarantees.

This is an audit of the supplied dossier only. I have not authenticated the paper, correspondence, archive schemas, literature, data, code, or ledger. A finding below identifies a defect in the argument as presented; it does not establish that an unseen implementation contains the same defect.

## 1. Severity-tagged findings

### Provenance and statistical firewall

| ID | Severity | Finding and required correction |
|---|---|---|
| G1 | **P1** | **Provenance is asserted rather than demonstrated.** The archive origin, release/schema version, complete file inventory, query predicates, row counts, source-ID joins, units, and downloaded-object hashes need a reproducible manifest. Official hosting alone does not validate field interpretation or custom extraction. |
| G2 | **P1** | **The custom CDN reader is an unvalidated measurement instrument.** HEALPix routing, row-group pruning, nested/null columns, source-ID integer precision, retries, and duplicate handling need comparison with an independent retrieval route or complete known shards. “Complete set” and population denominators depend on this. |
| G3 | **P1** | **The ledger hash is not scientific authentication.** A hash chain can demonstrate internal continuity against a trusted checkpoint. It does not establish truthful inputs, correct calculations, original timestamps, or independently verified provenance. |
| G4 | **P0** | **Romano–Wolf validity is not established by naming the procedure.** These tests involve different samples, selected objects, correlations, and null distributions. Supply the joint resampling construction, dependence unit, null centering, sidedness, and justification for strong FWER control. Independently shuffling heterogeneous statistics and taking their maximum is not automatically valid. |
| G5 | **P0** | **The declared testing family omits extensive adaptive exploration.** Alternative cuts, survivor investigations, correlations, selected stars, model variants, and discarded hypotheses all matter. Adjustment over nine final tests does not retrospectively control the entire discovery process. Freeze a confirmatory family and validate on unused data, or label these exploratory results. |
| G6 | **P1** | **`B = 5000` gives a Monte Carlo resolution floor.** With the usual plus-one estimator, `0.0002` is approximately the smallest reportable adjusted p-value. Report exceedance counts, Monte Carlo uncertainty, and seeds; do not treat that number as a precisely resolved tail probability. |
| G7 | **P0** | **The e-values are not auditable.** Each requires its precise null, payoff/betting function, filtration, predictable tuning, ordering, selection treatment, and proof that its null expectation is at most one. “Never `1/p`” is necessary housekeeping, not evidence of validity. |
| G8 | **P0** | **The POPPER product has an apparent dependence failure.** The five reported values E1–E5 multiply to approximately `2.16 × 10^267`, matching the claimed combined value. E2 and E5 concern overlapping DACE investigations. Multiplying individually valid e-values is generally invalid under arbitrary dependence. Independence or a valid joint conditional construction must be demonstrated. |
| G9 | **P0** | **A global combined rejection would not falsify all five claims individually.** Even a valid product against the intersection of five nulls establishes that at least one is false. It does not establish five separate falsifications. State the logical null and report claim-specific decisions. |
| G10 | **P1** | **e-BH does permit arbitrary dependence among valid input e-values.** Dependence alone is therefore not a reason to reject the e-BH procedure. The blocking issue is the validity of the individual inputs. Its four reported rejections are arithmetically plausible conditional on that validity. |
| G11 | **P0** | **ICP outputs are repeatedly overinterpreted.** Accepted subsets do not prove an identified causal mechanism; rejected invariance does not identify triples; an intersection containing only `G_mag` does not prove that brightness is the sole causal parent. The causal graph, environment construction, selection mechanism, model assumptions, and power must support those interpretations. |
| G12 | **P1** | **The firewalls are not independent replications.** Romano–Wolf, e-values, correlations, and catalog flags often reuse the same measurements. Agreement among them does not multiply the underlying empirical evidence. |

### Track 1A — DACE acceleration and missing-RV white dwarfs

| ID | Severity | Finding and required correction |
|---|---|---|
| A1 | **P1** | **The sign excess is a selected-sample result.** Specify whether inclusion required a DACE acceleration, a significance threshold, particular instruments, or a pipeline quality decision. Independent Bernoulli signs with probability one-half are not guaranteed when stars share instrumental calibration errors. Distinguish the overall sign excess from the separate `>5σ` tail counts. |
| A2 | **P1** | **The “hemispheres” are declination strata divided at `+15°`.** They are neither celestial hemispheres nor exclusive instrument samples. Agreement across these strata does not isolate a HARPS mechanism or establish independent replication. |
| A3 | **P1** | **The quiet-star WLS regression is selected on its response and another fitted statistic.** Truncating `|accel_spect|` and selecting low tangential SNR can alter slopes, intercepts, and uncertainty calibration. Account for measurement error in the predictor, shared systematics, intrinsic scatter, and outcome-dependent selection. The quoted `>120σ` excludes a particular fitted linear model under its assumptions, not every perspective-correction failure. |
| A4 | **P1** | **HARPS-2015 is a hypothesis, not an identified root cause.** A step’s fitted slope depends on actual observing times, weights, instrument mixtures, stellar properties, and fitted offsets. Hemisphere, amplitude, and approximate baseline consistency are insufficient. Fit epoch RVs with instrument-specific offsets and a dated step, and compare against competing models. |
| A5 | **P0** | **Large constant-RV p-values do not demonstrate flatness or rule out DACE slopes.** They can reflect low power, inflated uncertainties, clipping, or the tested model’s calibration. Test each proposed DACE slope against the actual Gaia times and uncertainties, with injection–recovery and overlapping-epoch checks. “6/6 completely flat” and the corresponding decisive kill test are unsupported. |
| A6 | **P0** | **The drift-versus-scatter comparison uses incompatible quantities.** A uniformly sampled linear drift with end-to-end range \(D\) has standard deviation \(D/\sqrt{12}\). For G 111-47, `1.48 km/s` corresponds to approximately `0.427 km/s`, close to the reported robust scatter `0.365 km/s`, rather than a fourfold contradiction. Actual sampling and the robust estimator still require simulation. |
| A7 | **P0** | **The Tabit “geometric impossibility” is false without an orientation constraint.** A companion’s acceleration may lie almost along the line of sight, producing large RV acceleration and arbitrarily small sky-plane acceleration. Converting the radial acceleration into an equivalent angular scale does not impose a minimum tangential acceleration. Long-period configurations are not excluded by the stated ratio alone. |
| A8 | **P1** | **Exact perpendicularity suggests an implementation convention; it does not uniquely prove its origin.** Establish the definitions of coordinate acceleration, covariant tangential acceleration, and spherical connection terms. Inspect the missing-RV prescription before attributing an explicit `v_r = 0` substitution. |
| A9 | **P0** | **The missing-RV WD argument includes circular corroboration.** If `vr_from_atan` and `rv_astrom` are transformations of the same acceleration estimate, their agreement is not an independent check. PM alignment supports a perspective explanation but does not prove that every selected residual is unsubtracted perspective acceleration. |
| A10 | **P1** | **EV Lac’s negative uncertainty needs schema interpretation.** It is a useful quality-control report. Establish whether `−0.001` is a documented sentinel, an undocumented encoding, or a numerical error, and whether downstream software incorrectly treats it as an uncertainty. |

### Track 1B — White-dwarf candidates and van Maanen’s Star

| ID | Severity | Finding and required correction |
|---|---|---|
| B1 | **P1** | **The eightfold candidate enrichment needs comparable denominators.** WD and non-WD populations may have different eligibility, historical carry-over, detectability, and classification behavior. Give an exact contingency-table analysis and uncertainty interval, but do not interpret enrichment as a false-positive rate. |
| B2 | **P0** | **“4/4 fail forensic verification” exceeds the evidence.** A missing current orbit, low RUWE/AEN, a period near the baseline, a short circular orbit, or a scan-angle statistic does not individually falsify a planet. Separate retracted identification, weak support, plausible contamination, and a quantitatively rejected orbital solution. |
| B3 | **P1** | **Candidate probabilities and scan-angle fields need their documented semantics.** `exoplanet_candidate_hrd_proba` cannot be assumed to be a calibrated probability that a planet exists, especially for WDs. `phot_g_scanangle_sig24 = 4.27` is uninterpretable without its definition, calibration, and relevant multiplicity correction. |
| B4 | **P0** | **The raw-epoch likelihood may overcount independent observations.** The 711 CCD observations occur in only 81 transits and can share attitude/calibration errors. Diagonal WLS, `sqrt(reduced χ²)` inflation, CCD-based BIC, and formal RV significance do not handle that correlation. Use transit-level or block-correlated inference and show sensitivity. |
| B5 | **P1** | **The published and local models must be shown to represent the same observable.** Verify reference epochs, AL conventions, parallax factors, parameter transformations, calibration, and whether `OrbitalAlternativeJerk` fields describe additive or alternative models. Establish what “7p perspective acceleration” means: unrestricted two-component acceleration is not the same model as a single kinematic radial-velocity parameter. |
| B6 | **P0** | **The Keplerian BIC penalty is internally unexplained.** The reported numbers imply approximately 14 total parameters despite fixed `P` and `e`. A conventional fixed-`P,e` orbit adds five parameters to 7p, giving approximately `ΔBIC = +23.4`, not `+36.5`, from the reported χ² values. A fixed phase would change it again. Supply the actual parameter count; the qualitative preference may survive the correction. |
| B7 | **P0** | **A fixed-period/eccentricity fit does not falsify the free-orbit model class.** It can test that restricted candidate, subject to phase, orientation, and nuisance fitting. Test the actual published prediction, then explore its uncertainty region and relevant free-orbit alternatives before claiming orbit falsification. |
| B8 | **P1** | **AGIS-used selection can favor an AGIS-like solution.** Establish which observations and rejection rules NSS actually used. Excluded large residuals are a plausible diagnostic lead, but “NSS ingested uncleaned transits” is speculation until the processing masks and fits are compared. |
| B9 | **P1** | **The CV and agreement claims need dependence-aware interpretation.** Contiguous folds are useful, but acceleration/jerk fits extrapolate strongly at endpoints; fold losses are dependent. Published orbital parameters estimated from the full dataset also compromise a strict held-out interpretation. The local and NSD RVs share Gaia data, so their quoted “1.2σ agreement” cannot assume zero covariance. |
| B10 | **P0** | **The population null does not establish absence of a global bug.** Non-significant mean collinearity and correlation tests can miss a rare high-PM failure, opposing subgroup effects, or spatial dependence. The sampled shards also need representativeness checks. Report bounds on specified effect sizes and analyze the high-PM regime explicitly. |

### Track 1E — Gravitational-redshift pilot

| ID | Severity | Finding and required correction |
|---|---|---|
| E1 | **P1** | **The spectroscopic quantities need measurement-level provenance.** Primary-table presence alone does not establish that a value is an uncorrected line-of-sight spectroscopic shift. Verify barycentric conventions, prior gravitational-redshift corrections, line species, pressure/convective shifts, and realistic systematic errors. The two secondary values remain unsuitable for a quantitative promoted result. |
| E2 | **P0** | **The fitted slope is not a clean GR test.** A zero intercept, exact predicted redshifts, independent errors, and uncontaminated kinematic RVs are assumed without demonstration. Include mass–radius prediction uncertainty, line offsets, companion acceleration, and covariance. Rejecting `β = 0` does not uniquely attribute the signal to gravitational redshift. |
| E3 | **P1** | **The supplied pilot is in tension with its nominal GR prediction.** `β = 1.372 ± 0.129` is about `2.9σ` above one under the quoted model. `χ²(β=1)=12.4` for three fixed predictions is also poor nominal agreement. Do not frame the large reduction from `β=0` as successful quantitative GR validation. |
| E4 | **P1** | **The pilot depends materially on fit choice and exclusion.** Using the local RV for van Maanen’s Star gives `39 − (−18.25) = 57.25 km/s`, rather than `51.03`. Resolve the differing astrometric estimates and audit the GOF exclusion rule. A weighted mean across intrinsically different expected redshifts is descriptive, not a universal GR parameter. |

### Track 2 — PAIR_M1 and microlensing

| ID | Severity | Finding and required correction |
|---|---|---|
| M1 | **P0** | **The Kepler inequality is valid only for the correctly constructed physical relative acceleration.** `|a1−a2|` must be the norm of a vector difference in a common frame and epoch, with perspective and coordinate terms handled. It is not `||a1|−|a2||`, nor automatically a catalog field named `acceleration_diff`. A mismatch invalidates the central closure calculation. |
| M2 | **P0** | **Finite-baseline fitted coefficients are not automatically instantaneous Newtonian accelerations.** Jerk solutions, reference epochs, unresolved photocenters, and independent polynomial fits can break that identification. The inequality cannot be applied strictly to such coefficients without demonstrating the mapping and its approximation error. |
| M3 | **P1** | **“Simultaneous conservative 3σ” is not a demonstrated simultaneous confidence bound.** Include vector-acceleration covariance, cross-component/source covariance, parallax–separation dependence, mass-ratio covariance, separation uncertainty, non-Gaussianity, and the 68-object family. Marginal ±3σ endpoints do not automatically provide joint 3σ coverage. |
| M4 | **P0** | **The advertised correlations are partly constructed by definition.** If `m2 = m1 |a1|/|a2|`, the strong correlation between `m2` and `a1/a2` is not independent root-cause evidence. Heavy-versus-control comparisons are additionally confounded by their very different distances, separations, and solution types. |
| M5 | **P1** | **Catalog fields do not establish an omitted pipeline check.** Decode `'G'`, `physical_flags[2]`, and `total_mass_from_separation_au` from the exact schema and mass-estimation documentation. The latter may reuse the same acceleration information and therefore be a useful consistency check rather than independent corroboration. |
| M6 | **P0** | **Inner companions are a plausible explanation, not a uniquely identified physical root cause.** Alternatives include source/parameter mismatches, perspective residuals, photocenter effects, polynomial approximation errors, and other multiplicity configurations. Wider separations and a lower median blending statistic do not eliminate scan-dependent contamination. |
| M7 | **P0** | **The claimed exhaustive survivor audit has a denominator mismatch.** Nine objects with `ΓK < 2` are not the complement of 58 strict violations: that complement contains ten. Nor are they the complement of 61 astrometric violations or 63 point violations. Reconcile all memberships and inspect every object not excluded by the chosen uncertainty-aware rule. |
| M8 | **P0** | **The individual forensics do not establish `0/68` genuine BHs.** A known triple can contain a compact object; poor astrometry makes a mass unreliable rather than proving absence; slow projected PA motion does not uniquely determine orbital period or mass. WDS arcs require orbital inference, not uniform circular extrapolation. |
| M9 | **P1** | **The flagship triple evidence needs narrower interpretation.** A `55.6°` acceleration-PA change does not uniquely imply an 18-year orbit; projection and eccentricity matter. Give angle uncertainties and split-fit covariance. Validate the MSC association, and treat ROSAT as a positional/activity clue rather than a unique counterpart or multiplicity diagnosis. The AL-separation cut also changes scan-angle/time sampling. |
| L1 | **P0** | **“Numerical underflow” is not established.** Errors below `10⁻⁴` are nowhere near ordinary floating-point underflow. Zeros may represent missing/unfitted parameters, covariance failure, serialization, or sentinels. Establish the parameter state and schema before calling these underflowed measurements. |
| L2 | **P0** | **The microlensing e-value lacks a scientific null.** A prevalence of zero errors has no meaningful betting significance without a justified null probability and valid observation/selection model. This may be a deterministic catalog-quality problem that needs no hypothesis test. |
| L3 | **P0** | **The seven events are not established “genuine direct-mass” measurements.** Derive vector-parallax uncertainty with its east–north covariance, and mass uncertainty with θE–πE covariance and degeneracies. Check solution status, multimodality, θE provenance, and sensitivity to the arbitrary error floor. Zero errors can corrupt selection without themselves creating a large central mass. |
| L4 | **P0** | **`fs_g ≈ 1` does not identify a dark lens or remnant.** It limits fitted blended light under a model. Lens luminosity constraints require distance, extinction, photometry, crowding, and their uncertainties. The listed masses do not independently establish BHs, neutron stars, or even compact remnants. |

### Track 3 — Cepheids

| ID | Severity | Finding and required correction |
|---|---|---|
| C1 | **P0** | **The amplitude–VIM correlation does not uniquely identify dilution or falsify chromaticity.** The fitted VIM coefficient may be algebraically or statistically coupled to variability amplitude. Detection thresholds can favor large displacement coefficients at low amplitudes. Model those effects alongside color, period, distance, scanning, and genuine binaries. |
| C2 | **P1** | **The scan-angle correlation flags sensitivity, not an identified causal contribution.** Both quantities derive from related astrometric data. Supply null simulations, uncertainty treatment, and controls for common measurement/selection effects. |
| C3 | **P0** | **The AW Per Hausman significance needs the covariance of the two estimates.** Both fits use related Gaia data. The classic variance-difference formula requires specific efficiency and covariance assumptions; dividing by the 5p error alone is not a valid difference test. Use a joint covariance calculation or paired transit/block bootstrap. |
| C4 | **P1** | **The raw split halves do not reproduce the stated official 5p parallax.** Their average is approximately `0.9477 mas`, about `20.8 µas` above `0.9269 mas`. Agreement between the halves demonstrates repeatability of that reconstruction, not accuracy of the official value. Explain the offset and quote uncertainties. |
| C5 | **P1** | **AW Per’s external agreement is promising but conditional.** Authenticate the cited estimate and its independence, including Gaia priors and shared orbital inputs. The stated `0.26σ` requires an unstated combined uncertainty; it cannot be checked from `1.092 ± 0.029 mas` alone. One successful benchmark does not establish general VIM distance recovery. |
| C6 | **P0** | **The 75-shard statistic is not a Galactic H0 bound.** Representativeness, positive-parallax selection, distance-ladder membership, weighting, shared systematics, and the calibration fit matter. A weighted mean parallax replacement is not automatically the response of the full distance ladder. The broad `>1%` exclusion must be withdrawn. |
| C7 | **P0** | **The bootstrap interval is structurally suspect for population inference.** With only two nonzero replacements among 59 objects, ordinary resampling omits both in roughly 13% of replicates. A zero lower endpoint can therefore arise mechanically. It does not incorporate missed replacements, parallax/model uncertainty, sampling design, or uncertainty in population prevalence. |
| C8 | **P1** | **Non-significant period-group RUWE/AEN comparisons do not constrain hidden companions without power analysis.** Specify the detectable contamination difference and its interval. These diagnostics are neither complete nor direct tests of parallax bias. |

### Track 4 — Wide binaries

| ID | Severity | Finding and required correction |
|---|---|---|
| W1 | **P0** | **The RV cut is part of the selection function, not a neutral purification step.** RV availability, precision, binarity, orientation, and orbital velocity affect inclusion. Forward-model the same `|ΔRV| < 2 km/s` requirement under Newtonian and MOND alternatives before interpreting the surviving velocity distribution. |
| W2 | **P0** | **A fixed RV cut affects separation bins differently.** For a one-solar-mass pair, projected escape-speed scales are about `3.0 km/s` at 200 AU and `0.60 km/s` at 5000 AU. The cut can truncate genuine control systems differently from wide systems. Its direction of bias is not automatically downward; it must be measured. |
| W3 | **P0** | **The four-stage sequence is not a complete causal decomposition.** The samples change, cuts interact, and the CMD stage actually increases the reported wide-bin boost. Empirical mass detrending can also absorb a physical separation-dependent signal. Sequential changes in a statistic cannot uniquely allocate causation among four mechanisms. |
| W4 | **P1** | **“Exact 3D perspective” needs an explicit estimator and error model.** Distinguish projected versus true separation, transport velocities into a common frame, account for geometric RV differences, and propagate distance/RV uncertainties. A measured 5.1% processing change is not automatically a precisely known bias correction. |
| W5 | **P1** | **The remaining contamination controls are incomplete.** `degree == 1` only describes the detected candidate graph. It does not exclude undetected companions. One shifted-sky null realization does not establish contamination in the final Gold sample, especially for moving groups, spatial structure, and selection-dependent completeness. |
| W6 | **P0** | **The Gold null does not validate Newton or falsify MOND.** `p = 0.949` is failure to reject a particular distributional comparison, not equivalence evidence. Newtonian and MOND predictions require eccentricity, mass, external-field, projection, disruption, and selection modeling. Equal medians across separation bins are not themselves a gravity-law prediction. |
| W7 | **P1** | **The MOND comparison and scaling forecast are underspecified.** A universal `~1.19` boost is not established for these systems. The reported interval includes it. `SE ≈ 0.03` follows only from ideal square-root scaling with tenfold effective sample size, fixed selection, and negligible systematic floor. |
| W8 | **P1** | **Uncertainty and test targets need reconciliation.** Specify whether p-values test ranks, distributions, means, or median ratios; they need not match a ratio divided by its bootstrap SE. Resample appropriate spatial/system units, propagate measurement and mass errors, and validate the many adaptively chosen cuts on fresh regions. The hidden-RV result also fails the dossier’s own FWER threshold. |

### Track 5 — AGB/Mira

| ID | Severity | Finding and required correction |
|---|---|---|
| AGB1 | **P0** | **Distance correlation does not uniquely identify the mechanism.** Converting an angular astrometric-noise proxy into a physical length already introduces distance dependence. That is a strong warning against the proxy, but not proof of brightness as the sole cause or falsification of convection physics. |
| AGB2 | **P1** | **The matched analysis needs its effective sample and observation model.** State whether 64 means objects or matched pairs, use the matching in inference, and address color, variability phase, crowding, noise-floor censoring, distance errors, and radius provenance. Weak radius correlation at this sample size is not evidence that no physical scaling exists. |

### The Kepler diagnostic: what is mathematically sound

**P1 — Retain the inequality, but correct its scope.**

For two physical point masses interacting through Newtonian gravity, at an instantaneous epoch,

\[
\mathbf a_{\rm rel}=-\frac{GM}{r^3}\mathbf r.
\]

Writing \(s=r\sin\psi\) for projected separation gives

\[
a_{{\rm rel},\perp}=\frac{GM}{r^2}\sin\psi,
\qquad
\Gamma_K=\frac{a_{{\rm rel},\perp}s^2}{GM}
=\sin^3\psi\leq1.
\]

This condition holds for **unbound as well as bound Newtonian two-body motion**. It is not a binding test. A violation indicates incompatible measurements, masses, or two-body assumptions; it does not identify which failed.

For compatible angular units, angular relative acceleration \(a_\theta\), angular separation \(\theta\), and common parallax \(\varpi\),

\[
\Gamma_K
=
\frac{a_\theta\,\theta^2}
{G_{\rm AU}M\varpi^3},
\qquad
G_{\rm AU}\simeq4\pi^2
\]

when using AU, years, and solar masses. Thus:

- **P0:** parallax enters cubically when separation is inferred from that same parallax. A bound that varies only the acceleration conversion while leaving inferred separation fixed is incorrect.
- **P0:** independently fitted photocenter accelerations cannot simply be substituted for physical component accelerations.
- **P1:** large violations can remain valuable anomaly flags even when their exact significance and cause are unresolved.

## 2. Track-by-track verdicts

Here, **FAIL means the track’s central conclusion is unsupported as written**, not that its observations have no value.

| Track | Verdict | Defensible result at present |
|---|---|---|
| **1A — DACE and missing-RV WDs** | **FAIL** | A reported positive-sign imbalance, a plausible instrumental-offset hypothesis, and potentially important missing-RV conventions. Gaia constancy, the Tabit impossibility, and universal perspective identification are not established. |
| **1B — WD candidates/raw epochs** | **FAIL** | A promising conditional local-fit discrepancy for van Maanen’s Star and several candidate-quality concerns. Neither `4/4` planet falsification nor a global-bug exclusion follows. |
| **1E — GR pilot** | **PASS_WITH_CAVEATS** | Suitable as a measurement-development proposal. No quantitative GR validation or promoted slope result; spectroscopy, astrometric systematics, and model tension remain unresolved. |
| **2 — PAIR_M1 + microlensing** | **FAIL** | Potentially substantial catalog-consistency anomalies. Neither a demonstrated universal pipeline omission, `0/68` genuine BHs, numerical underflow mechanism, nor seven genuine direct-mass events is established. |
| **3 — VIM Cepheids + population** | **FAIL** | AW Per is a useful validation target. The causal dilution claim and Galactic H0 exclusion exceed the evidence. |
| **4 — Wide binaries** | **FAIL** | Strong sensitivity of the measured contrast to sample construction, with no detected Gold-sample excess. Complete confounder decomposition and gravity-law conclusions are unsupported. |
| **5 — AGB proxy dead-end** | **PASS_WITH_CAVEATS** | The current physical-length proxy fails validation and should not support a convection claim. The sole-cause ICP interpretation must be removed. |

## 3. DDRA ledger write-back verdicts

### Method: `gaia_dr4_kepler_closure_and_epoch_veto_v1`

**Verdict: PROVISIONAL.**

The method combines a sound physical consistency inequality with potentially useful epoch-level diagnostics. Its present mechanism statement overclaims both causal identification and statistical calibration.

Promotion to **QUALIFIED** requires all of the following:

1. **Validate the physical inputs.** Document field semantics, units, common-frame transformations, reference epochs, perspective terms, photocenter assumptions, and the distinction between vector difference and difference of magnitudes.

2. **Validate coefficient-to-physics mapping.** Demonstrate when finite-baseline acceleration/jerk parameters approximate instantaneous acceleration sufficiently for the test.

3. **Calibrate uncertainty jointly.** Propagate the full relevant covariance and nonlinear transformations. State source-level and family-level coverage separately.

4. **Validate against known cases and injections.** Recover clean two-body examples and injected triples, blends, wrong identities, perspective errors, and orbital curvature. Quantify false alarms and missed failures.

5. **Repair epoch-model comparison.** Resolve parameter counts, reconstruct the published observable, compare observation masks, model transit correlations, and distinguish restricted-candidate rejection from free-orbit rejection.

6. **Lock confirmatory evaluation.** Use unused objects or regions after choosing cuts and model variants. Establish valid multiple-testing and e-value constructions.

7. **Narrow the advertised function.** Use “flags two-body inconsistency and investigates possible causes,” rather than “rejects unresolved hierarchical triples.” Use “tests specified pipeline solutions,” rather than universally “falsifies spurious orbits.”

### Proposed dead-ends

| Item | Verdict | Acceptable revised ledger statement |
|---|---|---|
| **DEAD-22** | **REVISE** | “The specified aggregate PM-collinearity tests did not detect a population-level excess in the examined samples. Rare high-PM, spatial, or model-specific failures remain unresolved.” Include effect-size intervals and sampled coverage. |
| **DEAD-23** | **REVISE** | “The reported heavy PAIR_M1 masses have substantial unresolved consistency and multiplicity concerns and cannot currently substantiate a clean BH population.” Remove `0/68` as an established astrophysical exclusion and reconcile survivor sets. |
| **DEAD-24** | **REVISE** | “The present AEN-derived physical-length estimator failed distance/measurement-floor validation and is unsuitable for establishing convection scaling.” Remove “sole causal parent” and any rejection of convection itself. |
| **DEAD-25** | **REVISE** | “The raw wide-binary contrast is not robust to major changes in selection and velocity treatment. The selected Gold sample shows no detected excess, but selection-corrected Newton/MOND discrimination remains inconclusive.” Remove “complete decomposition” and “MOND illusion explained.” |

**P1 — Preserve the evidence history.** Revised entries should retain the original hypotheses, failed arguments, corrected calculations, selection changes, and uncertainty ceilings. A dead-end should close an unsupported inference or implementation route, not overrule an unresolved physical hypothesis.

## 4. Communication audit for Prof. Kervella

The follow-up should lead with a **small, reproducible catalog-consistency report**, separating observed fields from interpretations. Do not lead with the statistical firewall, BH-population collapse, or MOND result.

### Put front-and-center

1. **Missing-RV WD handling — P1.**  
   Provide source IDs, relevant catalog fields, coordinate definitions, and the reported directional pattern. Ask whether missing spectroscopic RV intentionally removes the radial perspective term and how users should interpret the resulting acceleration.

   Suggested wording:

   > “For several white dwarfs lacking `rv_spect`, we find a perspective-term pattern consistent with omission of the radial contribution. Could you confirm the missing-RV convention and whether the residual tangential acceleration should be interpreted accordingly?”

2. **EV Lac uncertainty encoding — P1.**  
   Report the exact source, field, value, and associated flags. Ask whether it is an intended sentinel. This is concrete and readily checkable.

3. **van Maanen’s Star as a conditional reproducibility discrepancy — P1.**  
   Present the observation mask, model equations, epochs, parameter counts, and residual diagnostics. Resolve the BIC accounting before sending numerical model-selection claims.

   Suggested wording:

   > “Our diagonal-WLS reconstruction on the AGIS-used CCD subset favors an acceleration model over the jerk and restricted orbital models we tested. We have not yet reproduced the NSS observation selection, covariance treatment, or full free-orbit search, so we regard this as a reproducibility discrepancy requiring comparison.”

4. **DACE sign imbalance — P1.**  
   Report the exact selection and sign counts. Identify the HARPS upgrade as one hypothesis requiring epoch-level testing. Do not describe the six Gaia RV summaries as decisive refutations.

5. **AW Per as a collaboration benchmark — P1.**  
   Present the catalog parallax difference and potential external agreement, conditional on verifying independence and uncertainties. Resolve the raw-reconstruction offset and correlated-estimator significance first.

### Caveat-tag or send separately

- **PAIR_M1 — P1:** Present as a resolved-pair mass-consistency question after validating field semantics and vector construction. Request clarification of quality flags and physical assumptions. Avoid “Newton’s law violation” as a description of the stars.
- **WD gravitational redshift — P1:** Present as a proposal to obtain reliable spectroscopic shifts and compare kinematic models. Include the current slope tension.
- **Microlensing zero errors — P1:** Report parameter states and examples as a schema/covariance-quality question. This may belong with a separate Gaia processing team.

### Hold back as scientific conclusions

- **P0:** “All six northern M dwarfs are completely flat.”
- **P0:** “Tabit is geometrically impossible for a long-period companion.”
- **P0:** “All four WD planet candidates are falsified.”
- **P0:** “All 68 heavy systems are false BHs.”
- **P0:** “Seven genuine direct-mass microlensing events.”
- **P0:** “Flux dilution is confirmed and chromaticity falsified.”
- **P0:** “A Galactic H0 shift above 1% is ruled out.”
- **P0:** “The MOND illusion is completely decomposed.”
- **P0:** `combined_e = 2.17e267` as validated evidence.

The strongest email would communicate **two or three precisely documented discrepancies and a request to compare processing conventions**. The dossier supports that approach; it does not yet support a broad corrigendum or discovery package.