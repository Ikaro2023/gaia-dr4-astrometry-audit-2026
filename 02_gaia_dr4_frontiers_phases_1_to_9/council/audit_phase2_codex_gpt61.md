**Neither DDRA method qualifies.** Phase-2 supports several descriptive results, but the qualification evidence contains implementation mismatches, dependent validation labels, and invalid simulation calibration.

Audit basis: inspected implementation and saved outputs; independently recomputed holdout counts, development overlap, sample coverage, and selected numerical checks. I did not read the other auditors’ conclusions or rerun the complete acquisition pipeline. P0 below means blocking the stated inference; P1 means a material limitation.

**Cross-program provenance**

- **P0 for reproducible qualification:** `13b` manually reconstructs Parts 2A/2B from hard-coded summary numbers rather than loading retained per-star/per-trial results. Those summaries cannot establish which executable generated them.
- **P1:** current `dr4_lib.py` hashes to `2bc02a7a7677b1d0a122dacf4dbe05623fa776a6449af5688732b33900481803`, whereas the result records `e5d528…471c922`. This establishes version drift, not an astrometric-math change. Preserve the actual run-version source and input/output manifests before claiming reproducibility.

**Program 1 — bright-star zero point and H₀**

- **P0 — unidentified absolute bridge.** Write \(z_F\) for the residual bias of WB faint secondaries and \(z_Q\) for that of QSOs. Then
  \[
  z_B=\Delta\varpi_{\rm WB}+z_F.
  \]
  Your prediction substitutes \(z_Q\) for \(z_F\). The unmeasured term \(z_F-z_Q\), spanning different magnitude, colour and sky distributions, is absent from the ±3.59 μas uncertainty. The secondary split tests differential stability within its range; it does not identify this missing absolute offset.
- **P0 — unsupported target extrapolation.** The untrimmed SH0ES box contains 182 pairs, with maximum primary colour only **BP−RP = 1.811**. A nominal box ending at 2.8 supplies no calibration there. kNN always returns neighbours, including outside supported colour space; that is extrapolation without an extrapolation-error model.
- **P1 — correlated calibration errors.** Eight selected QSO shards and 24 richest WB shards do not establish representative all-sky calibration. Spatial covariance, QSO purity, shared WB errors and selection-dependent clipping need explicit treatment. ESA documents substantial spatial astrometric systematics; \(\chi^2/\mathrm{dof}\approx1\) does not remove them. [ESA systematic-error documentation](https://gea.esac.esa.int/archive/documentation/GDR4/Data_processing/chap_cu3ast/sec_cu3ast_results/sec_cu3ast_syst.html).
- **P1 — cluster implementation/report mismatch.** The cluster reference is an inverse-variance **mean**, not `cluster_faint_med`. Reference uncertainty induces within-cluster covariance. The reported “jackknife” is the standard error of eight cluster estimates, not a delete-one-cluster re-estimation of the pooled statistic. Depth, spatial segregation and membership selection remain confounders.
- **P1 — fit nomenclature and uncertainty.** `12b` performs penalized optimization plus inverse-Hessian uncertainty: a local Gaussian/Laplace approximation, not demonstrated posterior marginalization. Its printed \(\chi^2(0.07)\) omits fitted `resid_dzp`, fixes scatter to 0.07 and uses \(N-1\); it is not the fitted model’s goodness-of-fit statistic. kNN uncertainties are reduced to one common scalar, losing calibration covariance.
- **Resolved caveat:** `95` is the standard DR4 six-parameter AGIS solution; DR4 does not retain the DR3 five-/six-parameter population split. The absence of `31` is therefore expected. [ESA secondary-source processing](https://gea.esac.esa.int/archive/documentation/GDR4/Data_processing/chap_cu3ast/sec_cu3ast_proc/ssec_cu3ast_proc_secondary.html).

| Claim | Verdict | Strict interpretation |
|---|---|---|
| Parallax-correction sign | **SUPPORT** | Subtract catalog bias; a positive corrected residual requires a negative additive correction. |
| QSO and WB sample means | **SUPPORT WITH CAVEAT** | Selected, clipped sample estimates with incomplete systematic covariance. |
| No faint-secondary drift | **DOWNGRADE** | No detected difference; limited sensitivity and no QSO–secondary bridge. |
| Independent absolute prediction −8.65 ±3.59 μas | **DOWNGRADE** | Conditional prediction assuming the missing transfer offset is zero. |
| Agreement with Cepheid free-ZP fits | **SUPPORT WITH CAVEAT** | Numerical compatibility under that assumption; not equivalence or independent validation of transferability. |
| \(H_{0,\mathrm{MW}}\approx72.3–72.5\) | **SUPPORT WITH CAVEAT** | Conditional MW-anchor rescaling with fixed slopes and other ladder rungs. |
| External SH0ES \(H_0\) measured to ±0.6 | **REJECT** | Neither a full ladder uncertainty nor a calibrated transfer-systematic uncertainty. |

**Program 2 — R2 qualification**

- **P0 — claimed AEN-free calibration contradicts code.** At `13_prog2:85`, split-half calibration explicitly calls **`include_aen=True`**. Only scan-law extraction for injections uses `False`. Consequently, Part 2A does not qualify the advertised AEN-free error model.
- **P0 — split halves are not independent external truth.** Shared attitude/calibration errors and common biases can cancel in odd–even differences. Adjacent transits can remain correlated. Catalogue agreement also reuses the same observations. These tests assess internal repeatability, not absolute bias or acceleration-tail coverage.
- **P0 — injection executable differs materially from the dossier.** `fast_orbit_veto_scan` searches **120 circular periods**, returns immediately, and applies **\(5\ln n\)**. It performs no advertised eccentric refinement. The dossier’s explanation involving a 20-frequency eccentric search and \(7\ln n\) is incorrect for the inspected implementation.
- **P0 — operating thresholds differ.** Headline power uses \(\Delta\mathrm{BIC}>-2.03\), while headline low FPR uses \(>10\). They are different operating points. Detection by a circular harmonic also does not establish correct eccentric-orbit recovery.
- **P0 — target-specific power is not target-specific.** The van Maanen test uses the **largest-transit-count surrogate scan law**, fixed 50 μas errors, supplied \(P,e\), a 30-phase search and \(\Delta\mathrm{BIC}_{4\mathrm{TI}}>0\). The earlier production check uses actual target epochs and 60 phases. The quoted 98% cannot qualify the actual target’s exclusion power.
- **P0 — holdout labels are endogenous.** `PAIR_M1` secondary masses derive from the same fitted accelerations used by closure/angle diagnostics. Thus high-/normal-mass separation is not independent anomaly truth. “Recall” and “FPR” are **H1/H2 trigger rates**, not validated sensitivity/specificity. [ESA mass-processing definition](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4nss/sec_cu4nss_masses/ssec_cu4nss_masses_processing.html).
- **P0 — post-holdout selection.** The frozen combined executable includes Blend. Removing it after inspection defines a revised decision rule. Prespecified components retain descriptive value; they do not automatically qualify the newly selected combination.
- **P1 — regime and control coverage.** Six bright stars cannot establish regime-wide calibration. Twenty clean scan laws omit realistic correlated, chromatic and gate-dependent nulls. Gaussian and quadratic-acceleration nulls have essentially the same residual law because the fitted baseline contains the injected quadratic terms. H2 selection by descending source ID covers only **six** base pixels, versus twelve for H1.
- **P1 — MC significance is approximate.** Independent Gaussian draws discard acceleration/parallax/mass covariance and asymmetric mass distributions. Error doubling does not establish coverage. At 2,000 draws, the threshold permits at most two successes; Monte Carlo SE near \(p=0.00135\) is approximately **0.00082**.
- **P1 — geometry is not assumption-free.** It uses fitted polynomial accelerations, their precision, perspective treatment and finite-baseline approximations. Angular thresholds lack uncertainty-aware calibration.
- **Flag correction:** most nonzero flags are **CURV**, meaning significant relative curvature—not demonstrated triples. H2 has CURV in **223/250** systems. [ESA flag definitions](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_non--single_stars/ssec_dm_nss_resolved_pair.html).

| Claim | Verdict |
|---|---|
| Zero overlap with the specified 256 development IDs | **SUPPORT** — independently verified for both components. |
| Universal independent-truth error calibration | **REJECT**. |
| Negative null BIC quantiles are inherently suspicious | **REJECT** — penalization can legitimately produce them; the executable mismatch is the issue. |
| 0/600 implies FPR <0.50% | **SUPPORT WITH CAVEAT** — one-sided 95% bound is 0.498%, conditional on the simulated null ensemble and executable. |
| Production orbital-search FPR/power qualified | **REJECT**. |
| Strong H1/H2 diagnostic separation | **SUPPORT** descriptively; **REJECT** as independent anomaly-classification validation. |
| Dynamical OR/AND rates | **SUPPORT** — recomputed 38/47 versus 31/250, and 28/47 versus 19/250. |
| H2 triggers are genuine triples | **REJECT** as established fact; requires external adjudication. |

**Program 3 — chromaticity and convection**

- **P0 — residual covariance is not the original sky covariance.** With fitted residuals \(r=My\),
  \[
  \operatorname{Cov}(r)=MKM^\top.
  \]
  Astrometric and chromatic fits create/remove cross-transit covariance and can absorb astrophysical variability. The scan-flip estimator needs null and signal injections through the entire fitting procedure.
- **P0 — causal decomposition is underidentified.** \(C_{\rm sky}\cos\Delta\psi\) assumes isotropic sky covariance. Instrumental covariance need not be angle-independent, and lag, scan angle, colour and pulsation phase can be coupled. Sign reversal alone does not uniquely identify convection.
- **P0 — convection detection is unsupported.** The final star-level tests give approximately 0.09, with no Mira–Cepheid separation in \(C_{\rm sky}\). Gate-model revisions and multiple lag choices make these exploratory results.
- **P0 — 6.01% is not a calibrated convection amplitude.** `sqrt(2*max(0,C_sky))` truncates noisy negative estimates, then interprets finite-lag covariance as a variance amplitude. Uncertainty, attenuation and the zero-lag covariance are unmeasured.
- **P1 — “instrumental variance removed” overstates identification.** Brightness/colour correlate with astrophysical pulsation. Generic magnitude thresholds are not observed gate assignments. In-sample removal needs predictive controls. The noise subtraction uses mean transit variance rather than the fitted residual covariance.
- **P1 — unequal treatment and controls.** SRVs lack epoch photometry; BRIGHT49 lacks the same correction. Their residuals cannot support equivalent “achromatic” comparisons or confirm saturation causation.
- **P1 — inference and scaling.** Star-level Wilcoxon avoids treating all pairs as independent replicates, but does not cure biased, heteroscedastic per-star estimators or its symmetry assumptions. Require pair-angle conditioning, adequate flipped-pair counts, multiplicity control, matched stellar controls, and angular-radius uncertainties including 2MASS phase/saturation and surface-brightness calibration.

| Claim | Verdict |
|---|---|
| Per-transit photometry fixes the constant-G bug | **SUPPORT**. |
| Selected Miras retain much larger residual RMS | **SUPPORT WITH CAVEAT** — residual variability, not identified convection. |
| 63.8% instrumental removal / zero Cepheid convection | **DOWNGRADE** — median fitted removal / no detected positive covariance; no equivalence bound. |
| Scan-flip establishes convection and 40–100 d turnover | **REJECT**. |
| Radius–residual correlation | **SUPPORT WITH CAVEAT** — exploratory, selected and potentially confounded. |
| 6% validates Chiavassa’s 5–11% prediction | **REJECT** — uncalibrated estimator and unmatched statistic/population. The paper establishes simulated photocentre excursions, not validation of this estimator. [Chiavassa et al.](https://arxiv.org/abs/1808.02548). |
| 17% total versus 6% correlated amplitude identifies missing physics | **DOWNGRADE** — compatible with several noise/signal decompositions; none identified. |

**Program 4 — wide-binary gravity**

- **P0 — mock statistic differs from observed statistic.** Observations profile six eccentricity values, mocks four; optimizer iteration limits also differ. Newton hits the excluded \(\gamma=1.6\) edge. These are not exchangeable evaluations of one statistic.
- **P0 — alternative generation is wrong.** `pool_k` is fixed once from the **Newton fit**, then reused for QUMOND mocks despite QUMOND’s different fitted \(\gamma\). Chance-component scaling also differs between generator and likelihood. The reported calibrated probabilities and 93% power are therefore invalid.
- **P0 — “physical” triple kicks are not physical vector kicks.** `hypot(v_kep,kick)` always increases speed, omitting random vector cancellation. The likelihood’s scale-invariant exponential is inconsistent with separation-dependent contamination.
- **P0 — gravity model is an approximation.** A hard-coded scalar boost applied to Newtonian templates is not a full QUMOND+EFE orbital prediction, including external-field orientation, true separation and orbital evolution. Correct Newtonian projection does not make this alternative exact.
- **P0 — isolation claim contradicts implementation.** Searches use only the primary’s shard, without neighbouring-shard coverage; radius is capped at **90″**, insufficient for 30 kAU throughout this sample. The cut is **Δpm <6**, with \(|\Delta\varpi|<3\sigma_{\varpi,3}+0.6\) mas, not the stated cuts. There is no explicit \(G<21\) filter. Failed reads default to uncontaminated.
- **P0 — triple survivor denominator is wrong for the selected sample.** Multiplying raw fraction by survival gives a fraction of the parent population. Assuming singles survive, the corresponding selected fractions are approximately **9.9% and 7.9%**, not 7.1% and 5.6%. Moreover, `K1_in>0.15` tests RV amplitude, not photocentre proper-motion contamination.
- **P1 — sample characterization.** Fourteen richest shards per base pixel provide coverage across twelve pixels, not a complete or uniform 100%-sky sample. The inspected 1,553-pair selection contains no explicit NSS-table veto.
- **P1 — likelihood omissions.** Missing measurement-error convolution, selection reconstruction, separation-dependent eccentricity, calibrated mass/extinction/metallicity errors, and realistic contamination can change the result. An absolute-magnitude interval alone does not establish main-sequence membership. Histogram discontinuities, single-start optimization and boundary fits require stability checks.
- **P1 — acceleration labels.** \(GM/s_{\rm projected}^2\) is an upper bound on the true Newtonian acceleration. The 3–10 bin is not guaranteed Newtonian; its excess suggests a modelling problem but does not identify its cause. Shared controls also correlate ladder-bin ratios.

| Claim | Verdict |
|---|---|
| Perspective correction barely changes this statistic | **SUPPORT WITH CAVEAT** — observed sample/result. |
| 209 pairs establish full-catalog isolation | **REJECT**. |
| Selected-sample ratio 1.188 ±0.077 | **SUPPORT WITH CAVEAT** — descriptive bootstrap result, not a gravity measurement. |
| Exact Newtonian projected observable fixes the old normalization | **SUPPORT**. |
| \(\Delta\ln L=+1.47\) | **SUPPORT WITH CAVEAT** — output of the specified approximate likelihood. |
| Calibrated p=.0299/.0990/.1194 and 93% power | **REJECT** pending identical-statistic, corrected-generator reruns. |
| Newton-plus-triples and QUMOND both remain viable | **SUPPORT WITH CAVEAT** — neither excluded; quoted calibration cannot substantiate precise compatibility levels. |

**DDRA governance decisions**

| Record | Decision | Required gate |
|---|---|---|
| `gaia_dr4_kepler_closure_and_epoch_veto_v1` | **Remain PROVISIONAL** | Versioned executable; AEN-free regime/tail calibration; production-identical injection tests; externally adjudicated labels; fresh locked evaluation of the final OR/AND rule with declared acceptance limits. Retire Blend now. |
| `gaia_dr4_parallax_bias_and_alias_veto_v1` | **Remain PROVISIONAL** | Measure the QSO–secondary transfer, cover reddened Cepheids, propagate spatial/kNN covariance, and validate target-domain coverage. Phase-2 does not qualify alias-veto performance. |
| `DEAD-38` | **WARRANTED, scoped** | Reject this standalone contamination veto for resolved `PAIR_M1` pairs. H2/H1 trigger rates are 64.0%/34.0%; reverse-direction Fisher \(p=1.33\times10^{-4}\). Call them proxy-group rates, not truth-labelled FPR/recall. |
| `DEAD-39` | **WARRANTED, scoped** | Reject the mismatched projected-velocity template. \(\tilde v=(v_{\perp}/\sqrt{GM/a})\sqrt{s/a}\), with joint position–velocity projection. The ≈12% bias is implementation-dependent; the likelihood-sign reversal is not gravity evidence. |

Audit trail: inspected scripts 12–15b/library, reconciled saved parquet counts, checked ESA definitions, and retained failed inference paths above. **No diary or DDRA ledger was written because this session permits read-only filesystem access.**