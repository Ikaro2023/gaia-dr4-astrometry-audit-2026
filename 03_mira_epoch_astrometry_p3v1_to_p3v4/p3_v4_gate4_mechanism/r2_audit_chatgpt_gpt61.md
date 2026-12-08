**ACCEPT LOCKED VERDICT: `INCONCLUSIVE_OR_CONFOUNDED`.** P3-v4 contains substantial observational evidence, but fails its confirmatory decision rule. “Narrow misses” do not change that result.

1. **Protocol, integrity and R1 compliance**

The four permitted inspections support the recorded verdict. Independently recomputed SHA-256 values match the supplied lock digest and frozen runner digest. The results record successful verification of the remaining frozen inputs and unblinded manifest; those underlying files were outside this inspection scope. Hash agreement establishes consistency, not independent proof of pre-unblinding chronology or official-data provenance.

The R1 amendments are represented in the lock, runner and reported diagnostics. **I cannot certify “ALL amendments cleanly implemented”:** the engine, fetcher and underlying coverage evidence were not inspected, and profile reconciliation remains imperfect.

A material correction to the supplied narrative: **T1 fails more than aggregate CV.** The runner requires an aggregate CV confidence lower bound above zero, plus positive CV point estimates in four mandatory slices. All four fail: minimum-G, acceleration, timescale and NSS-clean. Their empirical-p gates pass; their CV gates do not. T4b and T5 also correctly remain false.

Numerical qualifications remain:

- Five residual `prof > ll` cases, maximum `0.961727`, are an unresolved optimization-consistency issue. Their reported confinement to Quiet arms matters because Quiet comparisons are central.
- All four hierarchical fits hit `tau=0.005`. Successful optimization and quadrature agreement do not establish robustness to this variance boundary; coefficient intervals and LRT p-values remain working-model results.
- Zero jitter, full CV-fold retention and zero reported SVD rank loss are favorable diagnostics. Repeatability does not establish statistical correctness.

The “all thresholds from lock” description is also broader than the implementation: several selection, CV and numerical constants remain literal in the runner. This does not demonstrate post-unblinding alteration.

2. **Scientific synthesis**

Relative to the supplied P3-v3 history, P3-v4 adds fresh-star evidence and directly relevant Quiet controls. It **weakens a uniform Gate-4 × extreme-redness artifact as the sole explanation**: Quiet-small amplitudes are low, while several restricted Mira–Quiet contrasts are substantial. It does **not** eliminate PSF/calibration effects, particularly effects interacting with variability, brightness or observing conditions.

The within-large-Mira `col_span` test finds no positive adjusted monotonic association (`rho≈−0.002`, CI approximately ±0.286). That weakens a simple colour-amplitude explanation. It establishes neither linearity nor absence of nonlinear, phase-dependent or measurement-error effects.

The NSS-clean result shows that **catalogued flagged sources do not solely drive the fitted excess**. It does not exclude uncatalogued companions or unrecognized multiplicity.

The Mira–Quiet Gate-4 giant contrast is meaningful supporting evidence: matched amplitudes are approximately `0.523` versus `0.125 mas`. Nevertheless, normalized-amplitude and common-support criteria fail their locked thresholds. Formal confirmation of the composite Mira-specific claim is therefore absent.

The supplied post-hoc radius split suggests heterogeneity and motivates a fresh preregistered test. It neither rescues T1 nor independently replicates a selected threshold. P3-v3 artifacts and that exploratory split were not independently inspected here.

**Mechanism remains unresolved:** pulsation-amplified convection, asymmetric dust scattering, uncatalogued companions and high-amplitude `G_span` calibration effects remain viable. Dust-colour adjustment does not measure scattering asymmetry; covariate adjustment does not remove every calibration interaction.

3. **DDRA disposition**

Recommended ledger classification: **`INCONCLUSIVE_OR_CONFOUNDED` — completed preregistered study; confirmatory criteria failed; supporting model-dependent observational associations.**

Claim ceiling: **fitted excess and radius-proxy associations in the sampled Miras, with suggestive matched Quiet contrasts.** No confirmed physical mechanism, clean Mira specificity, universal radius law or predictive replication.

4. **Mandatory caveats — retain verbatim**

- “The locked confirmatory verdict is INCONCLUSIVE_OR_CONFOUNDED.”
- “The mid-IR predictor is a flux-derived radius proxy, not an independently measured photospheric radius.”
- “AMP_CONFOUNDED=False does not establish absence of amplitude-related calibration confounding.”
- “emp_Z is a standardized simulation statistic, not Gaussian discovery significance; p≈5×10⁻⁵ is the 20,000-draw Monte Carlo resolution floor.”
- “The post-unblinding radius split is exploratory and cannot amend the locked verdict.”

**Quantum labeling check:** inspected lock and results declare `strictly_classical=true`, `quantum_claims=0`; no quantum claim was identified in the inspected material.

No files were modified. The requested project diary could not be persisted under read-only access.