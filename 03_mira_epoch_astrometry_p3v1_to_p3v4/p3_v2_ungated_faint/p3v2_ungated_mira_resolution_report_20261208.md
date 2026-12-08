# Gaia DR4 P3-v2: Strictly Ungated & 2MASS-Unsaturated O-Rich Mira Resolution Audit

> [!IMPORTANT]
> **Strictly Classical Study (Zero Quantum Framing).**
> - **Pre-Unblinding Lock:** [P3_V2_UNGATED_PREREG_LOCK.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_ungated_faint/P3_V2_UNGATED_PREREG_LOCK.json) (`SHA-256 = 7ea2c016aff9c66b23c40bec5b1e478e955bea8ef0237559463a810a1576b589`).
> - **Locked Protocol Verdict (0 Overrides):** **`NEGATIVE_NO_UNGATED_2D_SIGNAL`** (all 3 gates `G1`, `G2`, `G3` failed; `XL` zero-gate median nested CV $= -0.0001 \le 0$).
> - **Unanimous Dual Blind Audit & DDRA Ledger Status (Claude Opus + ChatGPT `gpt-6.1-sol` — Option B):** **`NEGATIVE / INSTRUMENTAL_BARRIER_DIAGNOSED`** ([ddra_p3v2_ungated_receipt.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_ungated_faint/ddra_p3v2_ungated_receipt.json), DDRA `seq 159–160`, `chain_head = 3a1da46865033cc3e793a259127aeb59bd95479d886e9a5acb50985d8faa9106`, `verify: passed, entries: 160, issues: []`).
> - **Immutable Dual Audit Bundle:** [P3_V2_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_ungated_faint/P3_V2_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md) (`SHA-256 = afd878c698e1cf84b1b0bf69fce62c92dc39d89cba049b13e32768eb7aff950e`).

---

## 1. Study Design & Pre-Unblinding Integrity

Study P3-v2 was built to break the final two barriers left unresolved by Study P3-v1 (`266` stars, DDRA `seq 155–156`, `PROVISIONAL / INCONCLUSIVE`): bright-star Gaia gate/window-class systematics ($G < 11$) and 2MASS $K_s$ saturation (`Qflg D/E`).

- **Fresh Independent Cohort:** `155 / 155` O-rich Gaia DR4 Golden-Sample Miras (`10,799` matched astrometric+photometric transits; `0` dropped below `25` transits; `0` overlap with all `308` prior stars; zero `parallax` or `RUWE` columns fetched during selection).
  - **Primary strict zero-gate (`frac(G < 11) == 0`) & `K_qflg == 'A'` cohort (`N = 130`):** `61` `UNGATED_LARGE_A` (median $G = 13.32$, $\min G = 11.81$, $G_{\mathrm{BP}} - G_{\mathrm{RP}} = 7.45$, $\theta_R = 0.902\text{ mas}$) and `69` `UNGATED_SMALL_A` (median $G = 13.79$, $\min G = 12.36$, $G_{\mathrm{BP}} - G_{\mathrm{RP}} = 6.48$, $\theta_R = 0.299\text{ mas}$).
  - **Extended zero-gate `XL` cohort (`N = 16`):** `UNGATED_XL_ANYQ` (`frac(G < 11) == 0`, `K_qflg D/E`, median $G = 12.51$, $\theta_R = 1.352\text{ mas}$).
  - **Locked matched arm (`N = 34` zero-gate `K_qflg == 'A'` pairs):** `frac(G < 11) = 0.000` vs `0.000`, `col_span = 1.94` vs `2.22` (`SMD = -0.27`), `G_span = 2.39` vs `2.35` (`SMD = -0.24`), $\theta_R = 0.883$ vs $0.327\text{ mas}$ (`2.70x`); note residual imbalances persisted in `med_bprp_ep` (`SMD = +2.43`), `G - K` (`SMD = +2.76`), and `med_G` (`SMD = -0.91`).
- **Numerical Integrity & Disclosures:** Single-threaded float64 determinism self-test (`3` stars, `B = 20`) passed with `max|dREML| = 0.000e+00`, `max|dCV| = 0.000e+00`, `max|dBoot| = 0.000e+00`, and exact lower-triangular `np.linalg.cholesky` reconstruction error `max|L @ L.T - S| = 5.33e-15`. Minor protocol disclosure: the execution used `20,000` combined empirical Monte Carlo draws rather than the `10,000` written in the lock text (higher MC precision, zero direction change).

---

## 2. Locked Primary Results (`NEGATIVE_NO_UNGATED_2D_SIGNAL`)

![Gaia DR4 P3-v2 Ungated Audit & PFOV-FFOV Discovery](C:/Users/OFFICE3/.gemini/antigravity/brain/d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3/fig4_p3v2_ungated_audit.png)

| Locked Gate / Cohort | Key Metric | Observed Value | Locked Threshold | Status |
|---|---|---:|---:|:---:|
| **G1 (`UNGATED_LARGE_A`, `N=61`)** | Med $\hat{\sigma}_{2\mathrm{D,sky}}$ / Med LRT | `0.0042 mas` (floor) / `0.000` (`vperm=0.015`) | — | **FAIL** |
| **G1 (`UNGATED_LARGE_A`, `N=61`)** | Empirical boot `p_stouffer_z` / `p_sum_lrt` | `1.0000` (`Z = -3.92`) / `0.9990` (`p<.05: 1/61`) | `< 0.005` | **FAIL** |
| **G1 (`UNGATED_LARGE_A`, `N=61`)** | 5-fold nested CV $\Delta\mathrm{LPD}(\text{M3\_SUM} - \text{M3\_1D\_AL})$ | **`-0.0682`** (Wilcoxon `p = 1.4e-5`) | `> 0` (`p < 0.01`) | **FAIL** |
| **G2 (`PRIMARY_ZG_A`, `N=130`)** | Hierarchical $\gamma(\log_{10}\theta_R)$ (`tau = 0.050` floor) | `+2.161` (`p = 0.531`; **95% CI UNBRACKETED in `[-5, +5]`**) | `> 0`, `p < 0.005` | **FAIL** |
| **G2 (`PRIMARY_ZG_A`, `N=130`)** | Component specificity (partial Spearman $\rho$, 6 covs) | $\hat{\sigma}_{2\mathrm{D}}$: **`-0.062` (`p=0.493`)** vs $\hat{j}_{\mathrm{sum}}$: **`+0.322` (`p=2.65e-4`)** | $\rho_{2\mathrm{D}} > \rho_{\mathrm{jit}}$ | **FAIL** |
| **G3 (`Matched 34 pairs`)** | Paired $\Delta\log_{10}\hat{\sigma}_{2\mathrm{D}}$ / $\Delta z_{\mathrm{boot}}$ | `HL = +0.000` (`p = 0.653`) / `HL = +0.012` (`p = 0.969`) | both `> 0`, `p < 0.01` | **FAIL** |
| **G3 (`Matched 34 pairs`, diag)** | Paired white jitter $\Delta\log_{10}\hat{j}_{\mathrm{sum}}$ | **`HL = +0.133 dex` (`p < 1e-4`)** (`Tight 13p: p = 0.027`) | — | *reversed* |
| **`UNGATED_XL_ANYQ` (`N=16`, ZG)** | Med $\hat{\sigma}_{2\mathrm{D}}$ / `emp_p_z` / Med nested CV | `0.0042 mas` / `0.753` (`0/16`) / **`-0.0001`** (`p = 0.744`) | `CV <= 0` for NEG | **FAIL** |

> [!WARNING]
> **Critical Governance & Technical Qualifications Audited by Both Referees:**
> 1. **Effectively Zero Margin on XL Clause:** The locked decision table routed to `NEGATIVE_NO_UNGATED_2D_SIGNAL` rather than `INCONCLUSIVE_AMPLITUDE_ONLY` because `UNGATED_XL_ANYQ` median nested CV was `-0.0001 <= 0` (`+0.0001` would have flipped the branch).
> 2. **Unbracketed Hierarchical CIs (`07b_post_audit_verification.json`):** ChatGPT's blind code audit caught that `find_b` stopped expanding at `4.5` units even when flat likelihoods failed to cross `ll_full - 1.921`. Post-audit verification confirmed that `G2-H1` primary `log10_thetaR` (`ll(-5) = -11.969`, `ll(+5) = -11.774` vs `thr = -13.057`) and `G2-H2` `log10_R_PL` (`ll(-5) = -11.848`, `ll(+5) = -9.990` vs `thr = -11.911`) are **completely unbracketed across `[-5, +5]`** (`tau` pinned at `0.050` floor across all fits because `>70%` of stars sit at the `A2` floor). Thus `G2` is power-limited/non-identifiable rather than evidence that $\gamma = 0$.
> 3. **Scope of Falsification:** P3-v2 closes the **locked transit-level 7p+nuisance 2D sky-GP protocol** on ungated Gaia DR4 O-rich Miras as unsuccessful. It **does NOT falsify astrophysical AGB convection**: post-unblinding injection–recovery at the real observed `0.32 mas` white-noise floor showed only **`~4%` single-star detection (`LRT > 2.7`) at `c = 0.10` (`0.090 mas`)**, `12%` at `c = 0.20`, `16%` at `c = 0.35`, and `32%` at `c = 0.50` — so neither `5–11%` $\theta_R$ convection nor `0.35–0.50` $\theta_R$ signals are definitively excluded.

---

## 3. Strictly Segregated Post-Unblinding Mechanistic Diagnostics (Provisional / Non-Confirmatory)

Refusing to leave `emp_p_z = 1.0000` (`Z = -4.81` across `N = 130`; `70.3%` exact-zero LRT across all `155` stars vs `49.2%` in the Gaussian `M3_1D_AL` bootstrap; note `LARGE_A` excl-binary-like `N = 53` gave `Z = -5.37`) unexplained uncovered the dominant noise barrier:

1. **Star-Clustered Visit-Specific `PFOV − FFOV` Opposite-Sign Residual Oscillation ([07b_post_audit_verification.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_ungated_faint/07b_post_audit_verification.json)):**
   - Official ESA 2-bit FOV field `(transit_id >> 15) & 0x03` takes exclusively `{0: 5399, 1: 5400}` across all `10,799` transits (matching `100.00%` of `3,234` 106.5-min opposite-FOV pairs and `466` 6-hour same-FOV pairs).
   - **Star-clustered bootstrap (`10,000` star resamples) & per-star sign tests on `N = 130` primary zero-gate stars:**

| Sub-Day Lag Bin | Stars / Pairs | Pooled $\langle r_i r_j / \mathrm{Var}\rangle \pm \mathrm{SE}_{\mathrm{clust}}$ | $Z_{\mathrm{clust}}$ | Equal-Star $t$ | Per-Star Sign Test |
|---|---:|---:|---:|---:|---:|
| **`PFOV -> FFOV` (106.5 min)** | `130` / `2,778` | **`-0.4866 ± 0.0201`** | **`-24.16`** | `-20.13` | **`1+ / 129-` (`p = 1.92e-37`)** |
| **`FFOV -> PFOV` (253.5 min)** | `130` / `1,479` | **`-0.3703 ± 0.0252`** | **`-14.69`** | `-11.69` | **`18+ / 112-` (`p = 8.92e-18`)** |
| **`Same-FOV` 1-spin (6.0 h)** | `121` / `1,879` | **`+0.5022 ± 0.0355`** | **`+14.14`** | `+7.77` | **`109+ / 12-` (`p = 9.87e-21`)** |
| **`Diff-FOV` (7–11 h)** | `113` / `1,198` | **`-0.3552 ± 0.0388`** | **`-9.16`** | `-5.86` | **`25+ / 88-` (`p = 2.06e-09`)** |
| **`Same-FOV` 2-spin (12.0 h)** | `80` / `826` | **`+0.4459 ± 0.0564`** | **`+7.90`** | `+8.80` | **`68+ / 12-` (`p = 1.20e-10`)** |

   - **Why it crushed transit-level REML (`Z = -4.81`):** Consecutive `106.5`-min `PFOV -> FFOV` transits have identical scan angle ($\cos\Delta\psi \approx +1$), where a positive-definite 2D sky GP demands positive correlation, whereas real residuals are anti-correlated ($\rho \approx -0.49$, i.e. roughly half of transit variance is an opposite-sign common-amplitude FOV term above the 50% white-noise half-difference baseline).
   - **Provisional Mechanism:** Cross-visit correlation of visit-level `(PFOV - FFOV)/2` is `-0.0099 ± 0.0045` (`N = 30,482`), and pairwise residual differences correlate strongly with `colour_factor_al` differences (`corr(dr, dcf_al) = -0.506`). Crucially, the locked 7p design matrix omitted bare `colour_factor_al` (Gaia's 6th astrometric parameter) and `dC × FOV`; adding bare `cf_al` alone lowered `jit_m2` (`0.366 -> 0.297 mas`) yet left `PFOV->FFOV` autocorrelation at `-0.567` (and `-0.376` even with static `fov_sign`), pointing toward visit-varying chromatic/focal-plane LSF calibration residuals (epoch colour swing vs static `nu_eff`, CCD row/`zeta`, or window/gate differences). Across `396` stars (`7` cohorts across P3-v1 + P3-v2), visit-level `(PFOV - FFOV)/2` RMS grows strongly (though non-monotonically between bright `NEAR_MIRA` at `5.44` and faint ungated `SMALL_A` at `6.48`) from `0.045 mas` (Cepheids, `BP-RP = 3.03`) to `0.302 mas` (`LARGE_A`, `BP-RP = 7.45`).
2. **40-Second Intra-Transit 9-CCD Scatter:** Within single 40-second focal-plane transits (where AGB convection is frozen), empirical 9-CCD scatter `sig_tr` reaches `0.165 mas` (`4.1x` `sig_formal = 0.040 mas`) in `LARGE_A` and correlates with `jit_sum` at $\rho = +0.756$ (`p = 2.44e-25`; alongside `BP-RP` $\rho = +0.725$).
3. **Exploratory Visit-Collapsed (`PFOV + FFOV` Balanced Average) Check — Strictly Non-Confirmatory ([05g_visit_collapsed_exploratory.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_ungated_faint/05g_visit_collapsed_exploratory.py)):**
   - Canceling visit-level `PFOV - FFOV` drops residual RMS `0.333 -> 0.144 mas` (`LARGE_A`) and `0.241 -> 0.107 mas` (`SMALL_A`), removing the negative LRT bias (`frac(LRT=0)` returns from `70%` to `44–54%`).
   - In exploratory fits (`n_vis ~ 31`), `LARGE_A` shifts to `Z = +3.24` (`emp_p_z = 0.0010`, `emp_p_lrt = 0.0091`, `sig2D = 0.140 mas`), `XL` to `Z = +2.23` (`emp_p_z = 0.0153`, `sig2D = 0.250 mas`, `CV = +0.0432`, `p = 0.821` NS), and `SMALL_A` remains null (`Z = +1.07`, `p = 0.142`).
   - **Why this is NOT a detection:** In `LARGE_A`, 5-fold nested CV remains **negative (`-0.0870, p = 0.0303`)**, hierarchical $\gamma(\log_{10}\theta_R)$ stays **flat (`+0.101, p = 0.888`)**, white jitter collapses to its `0.003 mas` floor across all cohorts, and $\hat{\sigma}_{2\mathrm{D}} = 0.140\text{ mas} \approx \mathrm{rms}_{\mathrm{avg}} = 0.144\text{ mas}$ (the 2D GP absorbs the entire remaining variance). Any visit-level follow-up must propagate the exact linear averaging operator $y' = Wy, X' = WX, S' = WSW^\top$ (with bare `cf_al` and `dC × FOV`) on a **separately pre-registered, fresh independent star sample** with pre-unblinding power verification.

---

## 4. Mandatory Verbatim Caveats (Both Independent Blind Referees — Zero Overrides)

### From Claude Opus ([r2_audit_claude_opus.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_ungated_faint/r2_audit_claude_opus.md))
1. "The locked verdict NEGATIVE_NO_UNGATED_2D_SIGNAL refers only to transit-level 2D sky-GP excess under the locked 7p+nuisance model; it is not evidence against AGB convective photocentre motion, for which the design had ~4% power at 5–11% θ_R."
2. "The negative verdict depended on the XL cross-validation criterion (median ΔLPD = −0.0001 ≤ 0); this margin is effectively zero."
3. "Standardized Z < 0 (emp_p ≈ 1.0) indicates bootstrap-null misspecification due to unmodelled PFOV/FFOV anticorrelated structure, not 'strong evidence of absence.' G2 (τ at its 0.05 floor in all fits, γ CI [−2.59, +6.25]) and G3 (medians at the A2 floor; HL forced to 0 by ties) are power-limited and non-informative."
4. "The PFOV–FFOV visit-specific oscillation was identified after unblinding; its quoted significances treat transit pairs as independent and must be recomputed with star/visit-clustered resampling. The '83% of variance' figure does not subtract the 50% white-noise baseline, and the BP−RP trend is not strictly monotonic."
5. "The visit-collapsed result (LARGE_A Z = +3.24) is exploratory and hypothesis-generating only: cross-validation is negative, γ is flat, white jitter collapses to the floor, and σ₂D ≈ residual rms indicates the 2D GP is absorbing white variance."
6. "The locked design matrix omitted bare colour_factor_al and any colour × FOV term; this pre-registered specification gap is the leading candidate cause of the ~0.3 mas instrumental floor."

### From ChatGPT `gpt-6.1-sol` ([r2_audit_chatgpt_gpt61.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_ungated_faint/r2_audit_chatgpt_gpt61.md))
7. “P3-v2 is a negative result for the specified locked transit-level analysis and does not demonstrate the absence of AGB convection.”
8. “The reported real-noise power checks do not establish definitive exclusion of signals at 0.35–0.50 times the stellar angular radius.”
9. “The hierarchical confidence intervals require recomputation because the implemented search can return finite endpoints without bracketing the likelihood threshold.”
10. “The PFOV–FFOV residual pattern is a post-unblinding finding; its quoted significance and instrumental attribution remain provisional pending dependence-aware validation.”
11. “All visit-collapsed results are exploratory and non-confirmatory and cannot replace or overturn the locked primary verdict.”
12. “Photometric gate and 2MASS quality cuts are operational selection criteria; physical gate status, saturation freedom, historical blinding and archive provenance require independent supporting evidence.”

---

## 5. Archival Artifacts & Reproducibility Links

- Pre-unblinding lock & manifest: [P3_V2_UNGATED_PREREG_LOCK.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_ungated_faint/P3_V2_UNGATED_PREREG_LOCK.json), [MANIFEST_P3_V2_UNGATED.sha256](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_ungated_faint/MANIFEST_P3_V2_UNGATED.sha256)
- Primary locked code & results: [05_run_locked_p3v2_ungated_analysis.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_ungated_faint/05_run_locked_p3v2_ungated_analysis.py), [05_locked_p3v2_results.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_ungated_faint/05_locked_p3v2_results.json)
- Post-unblinding diagnostics & post-audit verification: [05h_post_unblinding_mechanistic_diagnostics.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_ungated_faint/05h_post_unblinding_mechanistic_diagnostics.json), [07b_post_audit_verification.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_ungated_faint/07b_post_audit_verification.json)
- Immutable dual audit bundle & DDRA receipt: [P3_V2_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_ungated_faint/P3_V2_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md), [ddra_p3v2_ungated_receipt.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/p3_ungated_faint/ddra_p3v2_ungated_receipt.json)
