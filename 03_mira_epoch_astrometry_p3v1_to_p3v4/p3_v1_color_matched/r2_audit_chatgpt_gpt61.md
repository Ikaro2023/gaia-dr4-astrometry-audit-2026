**Verdict: retain `INCONCLUSIVE`; DDRA status should be `PROVISIONAL / INCONCLUSIVE — numerical audit unresolved`.** The study contains an interesting association, but its strongest significance claims are numerically unreliable. Neither `CONFIRMED` nor `DEAD-END` is justified.

No file matching `*r2_audit*` was opened. All checks were read-only.

**1. Protocol and numerical integrity**

The lock SHA-256 matches exactly. The parquet contains **266 unique stars, 20,611 transits, minimum 31 transits**, and all 15 primary pairs. Its stored LRTs and `sigma_2D = sqrt(2) A2` agree exactly with their component columns. The 42-star exclusion and pre-unblinding chronology cannot be independently established from these outputs and hashes alone.

The Cholesky repair is legitimate: `cho_factor(...)[0]` contains unspecified values outside its selected triangle and must not be multiplied directly by a random vector. The replacement reconstructs the intended covariance. [SciPy documents this explicitly](https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.cho_factor.html).

However, **“fixed ONLY that software bug” overstates protocol fidelity**:

- Replacing conservative bootstrap z-scores with **mid-p z-scores changes the inferential statistic after unblinding**. It is a disclosed amendment, not merely a matrix repair.
- The lock specifies `B=100` for A1/cepheids and `B=60` for other LPVs; execution assigns **all NEAR_MIRA `B=100`**.
- The retained determinism result tests **three stars, B=20, using the original buggy bootstrap**. It does not validate the repaired bootstrap across the cohort.

The conservative exceedance arithmetic and stored mid-p arithmetic are internally consistent. But the claim **`E[z_mid]=0 under null` is false in general**. For a limiting null with half its probability at zero and a continuous positive remainder, the mid-p transformation gives:

\[
E[z]=0.06170,\qquad \operatorname{Var}(z)=0.72366,
\]

rather than zero and one. Consequently, `sum(z)/sqrt(N)` followed by a standard-normal tail is **not automatically calibrated**. Calibrate the complete combined statistic under the null; individual bootstrap quantiles do not accomplish this.

**The hierarchical optimizer has a demonstrated, substantive failure.** I reproduced the original full/null fits, then changed starting points while retaining the same objective, data, bounds, and profiles:

| Model | Stored p | Reported full log likelihood | Better null log likelihood found | Diagnostic p using unchanged full fit |
|---|---:|---:|---:|---:|
| H1, 163 Miras | 2.18×10⁻⁵ | −38.157314 | −43.520247 | **0.00106** |
| H2, 163 Miras: `b_R` | 6.35×10⁻⁷ | −37.650379 | −44.929103 | **0.000136** |
| H1, excluding binaries | 4.88×10⁻⁸ | −10.391605 | −12.560470 | **0.0373** |

These are **counterexamples to the reported optimization, not certified replacement p-values**. Global optimization and numerical convergence remain unproven.

S4b is worse: its original constrained `b_R=0` fit has log likelihood **−8.535274**, exceeding the supposedly unrestricted maximum **−10.237906**. The code hides this impossible ordering with `max(0, LRT)`, producing `p=1`. Starting the unrestricted fit from that null solution finds **log likelihood −8.499739 and `b_R≈+0.0152`**, rather than +0.605. The published S4b estimate, p-value, and interval cannot be accepted as a coherent likelihood analysis.

Further numerical/model limitations:

- The integration spacing is **0.05 dex**, while fitted intrinsic scatter repeatedly reaches its **0.02-dex lower bound**. Even an otherwise constant profile gives Gaussian normalization **1.0850 versus 0.9150**, depending on grid alignment. This can create artificial likelihood structure.
- The integration omits amplitude tails beyond the grid; no tail-convergence demonstration is supplied.
- The advertised nine-point EIV quadrature is unused. The implementation uses analytic Gaussian convolution with an estimated marginal shrinkage factor, including an arbitrary `kappa≥0.25` floor. This is not a general multivariate EIV treatment.
- `R_PL × plx_PL = theta_R` to **1.1×10⁻¹⁶ dex** in the table. H2’s predictors therefore share construction and measurement errors; perturbing only `R_PL` does not propagate their joint uncertainty.
- The saved profile grid beats the reported unrestricted per-star maximum by **0.180 log-likelihood units for one star**, independently demonstrating imperfect optimization.

**2. Scientific interpretation**

**The locked overall non-pass is correct.** G-GEOM has **12/99**, with binomial `p=0.003937`; it needs **14/99** (`13/99` still gives `p=0.001334`). G-MATCH also fails: amplitude Wilcoxon `p=0.161`, z-score `p=0.0555`, and the required lower-quartile shift is **exactly zero**. Underpower explains limited informativeness; it does not convert these into successful tests.

The full-cohort G-SCALE flag records the submitted calculation. **It should not be treated as an independently validated pass**, given the optimization and integration failures.

**The old `col_span` artifact hypothesis is weakened, not cleanly refuted.** The negative marginal correlation and persistence after span adjustment argue against a simple positive `col_span`-only explanation. They do not eliminate chromatic or brightness-dependent systematics. Despite its name, A1 has substantial predeclared imbalance: standardized differences are **−1.148 in G, +1.064 in mean BP−RP, −0.669 in `col_span`, and +1.673 in G−K**. The specificity control has median BP−RP **3.03**, versus **5.44** for NEAR_MIRA, limiting extrapolation to the reddest targets.

**There is no contradiction between the association tests and weak nested CV.**

- NEAR–FAR separates fitted amplitudes, including a large population at the optimization floor: **57/75 FAR_MIRA versus 37/99 NEAR_MIRA**. Its binary-excluded MW `p=8.14×10⁻¹⁰` is reproducible, but tests distributional separation, not the physical identity of the fitted component.
- H1 measures a conditional population association. Its claimed binary-excluded **`p≈4.9×10⁻⁸` does not survive the optimizer audit**.
- Nested CV asks whether adding sky covariance improves prediction beyond existing along-scan covariance. The median NEAR_MIRA improvement is **−0.00152**, with **40/99** positive. The total is positive (**+143.27**), so this is heterogeneous evidence, not universal absence.
- For large, binary-excluded stars, median **nested SUM−1D CV is −0.622**, with **10/25** positive. The quoted **+0.871** compares **2D-only against 1D-only**, a different question.
- Angular amplitudes can scale with distance under multiple stellar or instrumental explanations. That does not establish a physical-radius dependence or convection.

Binary-like exclusion is also **outcome-dependent**, partly using `sigma_2D/theta_R>0.30`; it is not an independently verified binary catalogue. Correlations of jitter and along-scan amplitude with the same size proxy further weaken component-specific interpretation.

**DDRA:** preserve the positive descriptive association, failed gates, and numerical failures. Require reliable likelihood optimization, converged integration, joint EIV treatment, and combined-statistic calibration before promotion.

**3. Six sentences to reproduce verbatim**

> “The preregistered overall verdict is INCONCLUSIVE, and the study does not establish convection-driven photocenter variability.”

> “The Cholesky covariance repair is justified, but the post-unblinding mid-p transformation changes the inferential statistic and its Stouffer calibration remains unvalidated.”

> “The reported hierarchical significance levels are unreliable because better constrained fits were found, and S4b’s reported unrestricted maximum is inferior to its own null fit.”

> “The results weaken a simple col_span-only explanation but do not exclude residual chromatic, brightness-dependent, or other instrumental systematics.”

> “Angular-size association and near–far amplitude separation do not by themselves establish sky-coherent predictive improvement or a physical-radius mechanism.”

> “The DDRA record remains PROVISIONAL / INCONCLUSIVE pending numerical repair and calibrated reanalysis; neither CONFIRMED nor DEAD-END is warranted.”

The report and audit trail are recorded in this conversation; filesystem restrictions prevented saving the requested project diary.