# Gaia DR4 P3 Color-Matched & Nested-REML Mira Convection Audit

**Strictly classical astrophysics study — zero quantum claims.**
- **Locked Pre-Registration SHA-256:** `43e7e4763a7d584b6101dc17750b1232232d69b0a1fbb0645a14199dff9b5ae9` ([P3_COLOR_MATCHED_PREREG_LOCK.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_color_matched/P3_COLOR_MATCHED_PREREG_LOCK.json))
- **Immutable Dual Blind Audit Bundle SHA-256:** `0194438cfed8025a5f5f806f948931869adf1f9667e73e597522527aa3de47e1` ([P3_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_color_matched/P3_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md))
- **DDRA Cryptographic Ledger:** `seq 155–156`, `ddra feedback verify` → `passed: true, entries: 156, issues: []` ([ddra_p3_color_matched_receipt.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_color_matched/ddra_p3_color_matched_receipt.json))
- **Independent Cohort:** `266 / 266` Gaia DR4 Golden-Sample stars (`20,611` matched transits, minimum `31` transits/star, **zero overlap** with all 42 stars of the earlier exploratory pilot).

> [!IMPORTANT]
> **Binding Locked & Audited Verdict: `INCONCLUSIVE` (`PROVISIONAL / INCONCLUSIVE` in DDRA — 0 overrides).**
> Neither **CONFIRMED** nor **DEAD-END** is warranted. Linear `col_span`-only confounding from the earlier 29-star pilot is strongly disfavored ($\rho = -0.174$, $p = 0.027$; `FAR_MIRA` has *larger* color swings than `NEAR_MIRA`, `2.43` vs `2.05 mag`, yet collapses to the amplitude floor), compact red-Cepheid specificity passes (`2/61` at $p < 0.01$, CP95 upper bound `0.100`), and total astrometric excess scatter scales cleanly with the 2MASS IR angular-size proxy $\theta_R$ ($\gamma \approx +1.14\text{–}1.31$ after post-audit multi-start repair). However, **a distinct 2D sky-plane convective component beyond 1D along-scan/bright-star excess noise is NOT established**: `G-GEOM` missed its binomial $p < 0.001$ gate (`12/99`, $p = 0.00394$), `G-MATCH` failed (`N = 15` pairs, pre-declared underpowered at `8–28%`), per-star nested CV shows no improvement (`median ΔLPD = −0.002`), white jitter scales with $\theta_R$ almost identically to $\hat{\sigma}_{2\text{D,sky}}$ ($\rho = 0.555$ vs `0.564`), and the unsaturated 2MASS subsample (`N = 75`) is non-significant ($\gamma = +0.53$, $p = 0.179$).

![Gaia DR4 P3 Color-Matched & Nested-REML Mira Audit](C:/Users/OFFICE3/.gemini/antigravity/brain/d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3/fig3_p3_color_matched_reml_audit.png)

---

## 1. Why Miras vs. Cepheids Alone Could Never Match `col_span` — and How This Study Addressed It

Before fetching a single Gaia DR4 astrometric residual, blind inspection of `EpochPhotometry` across `266` independent Golden-Sample stars revealed a physical barrier: even the reddest, highest-amplitude Galactic Cepheids (`BP−RP = 3.03`) only span `col_span (p95−p05) = 0.23–0.37 mag`, whereas Miras span `1.25–2.94 mag` (TiO molecular bands). Consequently, Miras and Cepheids can never overlap in `col_span`.

To break the `col_span` confound while testing angular-size dependence directly, we pre-registered a **within-class Mira angular-size test** (`NEAR_MIRA` vs. `FAR_MIRA`, where `FAR_MIRA` shares the same pulsation class, ultra-red color, and *higher* `col_span`, while having `2.5×–4.2×` smaller 2MASS IR angular-radius proxy $\theta_R$), hardened via blind pre-unblinding review by **Claude Opus** and **ChatGPT (`gpt-6.1-sol`)** with:
1. **Exact nested REML** (`M3_SUM = 1D-AL + 2D-sky` over flat 7p astrometry + acceleration, with Gaussian-prior chromaticity, brightness, gate-step, and VIM `dG·sin/cos ψ`, `dcol·sin/cos ψ` nuisances analytically integrated into $\Sigma$, $\ell \in [20, 600]\text{ d}$).
2. **Exact 5-fold time-blocked joint CV** with mean-estimation uncertainty included in $V_*$.
3. **Per-star scan-preserving parametric bootstrap** under `M3_1D_AL` on real Gaia times $t_i$ and scan angles $\psi_i$.
4. **All-star 61-point hierarchical profile-REML** (`H1: log10 θ_R`, `H2: log10 R_PL vs log10 ϖ_PL` via non-astrometric Whitelock+2008 $K$-band PL distance), with **zero outcome filtering**.

---

## 2. Complete Summary by Independent Pool (`N = 266` Stars, `20,611` Transits)

| Independent Pool (0 overlap) | $N$ | med $\theta_R$ [mas] | med $G$ | med `BP−RP` | med `col_span` | med $\hat{\sigma}_{2\text{D,sky}}$ [mas] | med $\hat{\sigma}_{2\text{D}}/\theta_R$ | med `A1_AL` [mas] | med `LRT` | Boot $p < 0.05$ | Boot $p < 0.01$ | med CV `SUM−1D` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `RED_CEPHEID` | 61 | 0.156 | 11.92 | 3.03 | 0.28 | 0.0042 | 3.3% | 0.0030 | 0.000 | 4/61 (6.6%) | 2/61 (3.3%) | −0.060 |
| `FAR_SRV` | 20 | 0.274 | 10.01 | 3.13 | 0.68 | 0.0042 | 2.3% | 0.0057 | 0.000 | 1/20 (5.0%) | 0/20 (0.0%) | −0.158 |
| `FAR_MIRA` | 75 | 0.416 | 10.41 | 4.71 | **2.43** | 0.0042 | 1.1% | 0.0535 | 0.000 | 1/75 (1.3%) | 0/75 (0.0%) | −0.003 |
| `NEAR_MIRA` (all) | 99 | 1.735 | 8.63 | 5.44 | 2.05 | **0.2021** | **10.2%** | 0.0984 | 0.122 | 12/99 (12.1%) | 7/99 (7.1%) | −0.002 |
| `NEAR_MIRA` ($\theta_R \ge 2.0$, desc.) | 37 | 2.725 | 8.09 | 5.93 | 2.13 | 0.4102 | 13.4% | 0.1575 | 1.622 | 9/37 (24.3%) | 7/37 (18.9%) | +0.264 |
| `NEAR_SRV` | 11 | 1.531 | 6.79 | 3.65 | 0.61 | 0.1165 | 9.1% | 0.0030 | 1.097 | 2/11 (18.2%) | 0/11 (0.0%) | −0.438 |

---

## 3. Audited Gate-by-Gate Results & Post-Audit Numerical Repair

### Gate 1 (`G-GEOM`, `NEAR_MIRA`, $N = 99$) — **FAIL**
- **Bootstrap Cholesky bug fix (`06b`):** The initial run (`06`) passed `scipy.linalg.cho_factor(S_1d, lower=True)[0]` directly to matrix multiplication without zeroing the upper triangle, inflating null `boot_lrt_q95` to `22–92`. Script [06b_fix_bootstrap_cholesky_bug_and_recompute.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_color_matched/06b_fix_bootstrap_cholesky_bug_and_recompute.py) repaired only the Cholesky factor (`np.linalg.cholesky`) and added finite `z_mid` (disclosed post-unblinding amendment), leaving all real-data REML/CV/profile outputs unchanged. Control null calibration became exact (`boot_lrt_q95 = 1.57–1.70`, zero mass `48.7–50.8%`), and Claude's tie-edge check found `0/266` real stars in `(1e-9, 1e-4)`.
- **Recalibrated Stouffer** (using exact 50/50 null moments $E[z_{\text{mid}}] = 0.06170$, $\operatorname{Var}(z_{\text{mid}}) = 0.72366$): `z = +3.87` ($p = 5.51 \times 10^{-5} < 0.001$), and median $\hat{\sigma}_{2\text{D,sky}}/\theta_R = 10.18\%$ (`95% CI [6.54%, 12.79%]` $\in [2\%, 15\%]$).
- **Failed sub-criterion:** Calibrated $p_{\text{boot}} < 0.05$ count is **`12/99`** (binomial $p = 0.00394 > 0.001$; needed $\ge 14/99$).
- **Critical geometric weaknesses:** Excluding `21` binary-like stars (`N = 78`), recalibrated Stouffer drops to `z = +1.62` ($p = 0.0526$, `5/78`); median nested CV `ΔLPD(M3_SUM − M3_1D_AL) = −0.002` (`−0.622` on large binary-excluded stars); and visit-block (`4 d`) scan-angle permutation null median LRT (`0.208`) exceeds the observed median (`0.122`).

### Gate 2 (`G-MATCH`, `Arm A1-Primary`, $N = 15$ O-Rich Pairs) — **FAIL** (Pre-Declared Underpowered)
- Pre-unblinding simulation predicted only `8–28%` power at $N = 15$ pairs (`p < 0.01`), and `A1-Primary` retained predeclared covariate imbalance (`SMD = −1.148` in $G$, `+1.064` in `BP−RP`, `−0.669` in `col_span`, `+1.673` in $G-K$, `0.000` in $\log\sigma_{\text{AL,pred}}$ and `is_C_star`).
- **Observed paired shifts:** `7` Large $>$ Small, `1` Small $>$ Large, `7` ties at lower bound (`HL Δlog10 σ_2D = +0.641`, Wilcoxon $p = 0.161$, `q25 = 0.000`; `HL Δz = +0.534`, Wilcoxon $p = 0.0555$). Excluding binary-like pairs (`N = 11`): `6` vs `0` non-tied pairs (`HL Δlog10 σ_2D = +0.836`, $p = 0.0313$; `HL Δz = +0.579`, $p = 0.0195$).
- **Compact Red-Cepheid Specificity (`N = 61`):** **PASS** — `2/61 (3.3%)` at $p < 0.01$ (`Clopper–Pearson 95% upper = 0.100 <= 0.20`), `4/61 (6.6%)` at $p < 0.05$.

### Gate 3 (`G-SCALE`, `Arm C`, $N = 163$ Miras) — **Original Single-Start Optimizer Unreliable; Post-Audit Multi-Start Diagnostic**
Both blind referees independently caught a substantive numerical failure in the locked single-start `fit_hierarchical_profile` (`06`): local minima in constrained null fits inflated $p$-values (e.g., `S4a` dropped from `4.88e-8` to `0.0373` under ChatGPT's counterexample), `S4b`'s null fit (`−8.535`) beat its own unrestricted fit (`−10.238`, hidden by `max(0, LRT)`), and $\tau$ pinned at its `0.02 dex` lower bound with EIV variance substitution.

A **post-audit multi-start analytic-gradient diagnostic** ([08_post_audit_verification_and_figure_polish.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_color_matched/08_post_audit_verification_and_figure_polish.py), extended lower tail to `1e-4 mas`, `0.025 dex` fine grid, no EIV variance substitution, asserting `ll_full >= ll_null` on every covariate) produced converged interior-$\tau$ estimates (strictly diagnostic; does NOT override the locked `INCONCLUSIVE` verdict):

| Model (Post-Audit Multi-Start Extended-Tail Diagnostic) | $N$ | $\hat{\tau}$ [dex] | Target Slope | Estimate & 95% CI | Two-Sided $p$ | Note |
|---|---:|---:|---|---|---:|---|
| `H1` (all Miras, `log10 θ_R`) | 163 | 0.191 | $\gamma(\log_{10}\theta_R)$ | `+1.309 [0.709, 1.999]` | `6.10e-5` | Interior $\tau$; clean convergence |
| `S1a` (`H1` + `col_span` + `G_span`) | 163 | 0.190 | $\gamma(\log_{10}\theta_R)$ | `+1.282 [0.622, 2.027]` | `3.23e-4` | `col_span = −0.071` ($p = 0.62$) |
| `S4a` (`H1` excl. binary-like) | 131 | 0.050 | $\gamma(\log_{10}\theta_R)$ | `+1.144 [0.402, 2.007]` | `2.56e-3` | Survives binary-like exclusion |
| `S3` (`H1` 2MASS unsaturated `Qflg ∈ {A,B,C}`) | 75 | 0.050 | $\gamma(\log_{10}\theta_R)$ | `+0.526 [−0.218, 1.606]` | `0.179` | **Non-significant** in fainter/unsat slice |
| `H2` (all Miras, `R_PL` vs `ϖ_PL`) | 163 | 0.191 | $b_R$ / $b_d$ | `+2.136 [1.04, 3.28]` / `+1.176 [0.48, 1.96]` | `6.06e-4` / `1.42e-3` | Joint $R_{\text{PL}}, \varpi_{\text{PL}}$ EIV not propagated |
| `S4b` (`H2` excl. binary-like) | 131 | 0.050 | $b_R$ / $b_d$ | `+1.286 [0.107, 2.796]` / `+1.138 [0.33, 2.02]` | `0.0353` / `2.57e-3` | $b_R$ weakens (`> 0.005`) |

> [!CAUTION]
> **Critical Component-Specificity Check:** Across the `163` independent Miras, white along-scan jitter `jit_sum` correlates with $\theta_R$ almost identically ($\rho = +0.555$, $p = 1.6 \times 10^{-14}$) to $\hat{\sigma}_{2\text{D,sky}}$ ($\rho = +0.564$, $p = 4.8 \times 10^{-15}$), and `A1_AL` correlates too ($\rho = +0.343$, $p = 7.2 \times 10^{-6}$). Thus the observed size scaling is consistent with **size- and brightness-correlated excess astrometric scatter** (convection and/or bright-star calibration residuals), not yet proven to be a uniquely separated 2D sky-plane geometric signal.

---

## 4. Mandatory Verbatim Audit Caveats (Both Blind Referees — Zero Overrides)

### From ChatGPT (`gpt-6.1-sol`) — [r2_audit_chatgpt_gpt61.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_color_matched/r2_audit_chatgpt_gpt61.md)
> “The preregistered overall verdict is INCONCLUSIVE, and the study does not establish convection-driven photocenter variability.”

> “The Cholesky covariance repair is justified, but the post-unblinding mid-p transformation changes the inferential statistic and its Stouffer calibration remains unvalidated.”

> “The reported hierarchical significance levels are unreliable because better constrained fits were found, and S4b’s reported unrestricted maximum is inferior to its own null fit.”

> “The results weaken a simple col_span-only explanation but do not exclude residual chromatic, brightness-dependent, or other instrumental systematics.”

> “Angular-size association and near–far amplitude separation do not by themselves establish sky-coherent predictive improvement or a physical-radius mechanism.”

> “The DDRA record remains PROVISIONAL / INCONCLUSIVE pending numerical repair and calibrated reanalysis; neither CONFIRMED nor DEAD-END is warranted.”

### From Claude Opus — [r2_audit_claude_opus.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_color_matched/r2_audit_claude_opus.md)
> "The locked intersection–union verdict is INCONCLUSIVE; Gate 1 (G-GEOM) and Gate 2 (G-MATCH) failed, and no post-hoc subset, slice, or binary exclusion may be used to override this."

> "The bootstrap Cholesky correction (06b) was applied after unblinding; it altered only null simulation and not any real-data fit, but all per-star p-values and Stouffer statistics derive from the post-unblinding corrected run."

> "All H2 radius-scaling results (b_R, b_d) are unreliable: the population scatter τ is pinned at its lower optimizer bound (0.02 dex) and the S4b fit returned LRT = 0 (p = 1.0) inconsistent with its own point estimate, indicating non-convergence of the full model."

> "The θ_R scaling of σ_2D is matched in strength by total along-scan jitter (ρ = 0.555 vs 0.564), per-star nested cross-validation shows no preference for a 2D sky-plane component (median ΔLPD = −0.002), and the visit-block permutation null exceeds the observed median LRT; the result is therefore consistent with size/brightness-correlated excess noise rather than a distinct geometric 2D signal."

> "In the unsaturated 2MASS subsample (N = 75) the scaling weakens to γ = +0.46 (95% CI [−0.01, +1.03], p = 0.098), so bright-star calibration systematics have not been excluded."

> "Linear colour-span confounding is disfavoured but chromatic artifacts in general are not refuted, because the colour-matched G-MATCH arm did not achieve colour balance (col_span 2.10 vs 2.48) and was pre-declared underpowered (8–28%)."

---

## 5. Key Archived Files
- [P3_COLOR_MATCHED_PREREG_LOCK.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_color_matched/P3_COLOR_MATCHED_PREREG_LOCK.json) & [MANIFEST_P3_COLOR_MATCHED.sha256](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_color_matched/MANIFEST_P3_COLOR_MATCHED.sha256)
- [06_locked_p3_results.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_color_matched/06_locked_p3_results.json) & [08_post_audit_repaired_diagnostic.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_color_matched/08_post_audit_repaired_diagnostic.json)
- [06_per_star_reml_cv_bootstrap.parquet](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_color_matched/06_per_star_reml_cv_bootstrap.parquet) (`266` stars) & [05_locked_merged_transits.parquet](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_color_matched/05_locked_merged_transits.parquet) (`20,611` transits)
- [P3_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_color_matched/P3_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md) & [ddra_p3_color_matched_receipt.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_color_matched/ddra_p3_color_matched_receipt.json)
