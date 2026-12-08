# Study P3-v4: Hardware Gate-4 Ultra-Red Quiet Giant Control & Mira Comparison in Gaia DR4 (Strictly Classical)

> [!IMPORTANT]
> **Strictly Classical Study (`0` quantum claims).** Study P3-v4 was independently pre-registered on **`180` completely fresh, unseen Gaia DR4 Golden-Sample stars** (`0 / 663` overlap with all prior stars; `179 / 180` retained with `>= 25` matched transits; `15,067` transits including `10,601` in hardware `Gate 4`; clean classical directory `gaia_dr4_mira_p3v4_20261208`) with an independently published pre-unblinding lock digest (`8fa407fb9e4d1562986df2e89d17c923146fa47075e167dae60f1c4a683a5d42`) sealing all 5 code and blind-data files plus a post-unblinding manifest covering merged transits and complete 4-table official Gaia DR4 NSS/VIM/Resolved-Pair flags.
>
> **Unanimous Blind R2 Audited Verdict (Zero Overrides):**
> - **Locked Software Verdict:** **`INCONCLUSIVE_OR_CONFOUNDED`** (`T1=False` [failed 5 separate whole-visit CV sub-conditions], `T2=True`, `T3_PSF_TRIGGER=False`, `T3_QUIET_SMALL_OK=True`, `T4a=False`, `T4b=False`, `T5_MIRA_OK=False`, `T5_QUIET_OK=False`, `AMP_CONFOUNDED=False`).
> - **Claude Opus R2 & ChatGPT `gpt-6.1-sol` R2 (Unanimous):** **`ACCEPT LOCKED VERDICT: INCONCLUSIVE_OR_CONFOUNDED`** (`REPLICATION_NOT_ACHIEVED`, `MECHANISM_UNRESOLVED`, no change to evidence tier).
> - **Maximum Allowed Scientific Claim (Verbatim R2 Ceiling):** *"In a fresh Gaia DR4 sample, large-angular-size Miras show in-sample excess epoch-astrometric residual variance over a 1D model. Its median is higher than in color- and magnitude-matched quiet Gate-4 red giants. The excess gives no out-of-sample predictive gain under whole-visit cross-validation, does not separate from along-scan jitter or A1, and is not attributed to any physical mechanism."*
> - **DDRA Ledger Commit (`seq 167–168`):** `gaia_dr4_p3v4_gate4_ultrared_mechanism_v1`, `chain_head = 5f1bef5e...`, `ddra feedback verify` → `passed: true, entries: 168, issues: []`.

![Study P3-v4 4-Panel Audited Results](/C:/Users/OFFICE3/.gemini/antigravity/brain/d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3/fig6_p3v4_gate4_mechanism_audit.png)

---

## 1. Cryptographic Integrity, R1 Upgrades & Numerical Hygiene

All blind R1 amendments from Claude Opus and ChatGPT `gpt-6.1-sol` were folded into [p3v4_engine.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_mira_p3v4_20261208/p3v4_engine.py), [04_fetch_p3v4_epoch_astrometry.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_mira_p3v4_20261208/04_fetch_p3v4_epoch_astrometry.py), and [05_run_locked_p3v4_analysis.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_mira_p3v4_20261208/05_run_locked_p3v4_analysis.py) before freezing [P3_V4_PREREG_LOCK.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_mira_p3v4_20261208/P3_V4_PREREG_LOCK.json) and [P3_V4_LOCK_SHA256.txt](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_mira_p3v4_20261208/P3_V4_LOCK_SHA256.txt):

- **Verified execution metrics:** `179 / 180` stars (`1` dropped `< 25` transits: `2735144236198245376`), `179/179` stars with `5/5` valid whole-visit CV folds, `0` dropped `colour_factor_al` columns, **`0` covariance jitter events**, **`0 / 5,000` SVD bootstrap rank losses**, double-run determinism (`3` stars, `B=20`): `max|dREML| = max|dCV| = max|dBoot| = 0.000e+00`, `max|L·Lᵀ − S| = 1.07e-14`.
- **Complete 4-table Gaia DR4 official NSS/VIM/Resolved-Pair coverage:** `12 / 180` unique stars flagged (`nss_two_body_orbit: 3`, `nss_multiplicity: 7`, `nss_vim_fl: 2`, `nss_resolved_pair: 2`).
- **Disclosed remaining numerical issues (flagged by both R2 referees):**
  1. Five stars (all in the Quiet arms: `3` `QUIET_LARGE`, `2` `QUIET_SMALL`) retained residual profile-over-optimum gaps `prof_max_minus_ll > 1e-6` even after one reconciliation pass (max `0.9617` in log-likelihood on `2036923222637489920`), slightly understating those 5 quiet stars' LRTs.
  2. All 4 working hierarchical profile fits collapsed between-star scatter onto the lower bound **`τ_dex = 0.0050` (`tau_hit_floor = True`)**, making working-model `γ` LRT p-values likely optimistic upper bounds despite exact quadrature agreement (`quad_diff_vs_401 <= 5e-6`, `opt_success = True`, `cond = 4.3–11.3`).

---

## 2. Locked 4-Arm Results & Matched Gate-4 Comparisons (`N = 179`)

| Fresh Arm | $N$ (`G4`, `NSS`) | Med $G$ | Med $BP\!-\!RP$ | Med $\theta_{R,\mathrm{midIR}}$ (mas) | Med $\sigma_{\mathrm{2D}}$ (mas) | $\sigma_{\mathrm{2D}}/\theta_{R,\mathrm{midIR}}$ | $p_{\mathrm{boot}} \le 0.05$ | `emp_Z` (`emp_p_z`) | Whole-Visit CV HL `[95% CI]` | Pure 1-Gate (`B=100`, `X_gt=0`) | `W`-Op Ratio (same stars) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---:|
| `G4_QUIET_RED_SMALL` | 50 (49, 3) | 8.33 | 4.95 | 1.16 | **0.0853** | 0.075 | 2/50 (4%) | `+1.58` (`0.060`) | **−0.426** `[-0.823, -0.002]` | `Z=+1.0` (`0.065`) | `0.387` |
| `G4_QUIET_RED_LARGE` | 50 (50, 2) | 6.75 | 4.89 | 2.37 | **0.1429** | 0.052 | 6/50 (12%) | `+2.85` (`0.0033`) | **+0.024** `[-0.482, +1.290]` | `Z=+2.7` (`0.146`) | `1.287` |
| `G4_FRESH_SMALL_MIRA` | 30 (1, 4) | 10.60 | 5.27 | 0.53 | **0.0696** | 0.150 | 2/30 (7%) | `+1.66` (`0.052`) | **−0.532** `[-0.973, -0.104]` | n/a | n/a |
| `G4_FRESH_LARGE_MIRA` | 49 (49, 3) | 7.66 | 5.29 | 1.93 | **0.3207** | 0.135 | 11/49 (22%) | **`+6.29`** (`5.0e-5`†) | **−0.096** `[-0.763, +0.799]` | **`Z=+4.1` (`0.225`)** | **`0.981`** |

† `5.0e-5` is the plus-one 20,000-draw MC resolution floor; `emp_Z` is a standardized simulation statistic, not Gaussian discovery significance.

### Exact Locked Gate Outcomes (`05_locked_p3v4_results.json`)
- **`T1_MIRA_REPLICATION = False`:** Although in-sample bootstrap tests passed on the full arm (`emp_Z = +6.29, LOSO max p = 5e-5`), pure 1-Gate (`Z = +4.06, med = 0.225`), `W`-operator (`ratio = 0.981`), and all 6 sensitivity slices (`min_G >= 6.0 N=36 Z=+5.19`, `accel >= 0.05 N=37 Z=+5.23`, `ell2 < 570 N=38 Z=+4.53`, `NSS-clean N=46 Z=+6.12`, `|P−365| >= 40 N=25 Z=+3.64 p=4e-4`), **T1 failed on five separate whole-visit CV sub-conditions**: full-arm CI lower bound (`−0.763 <= 0`) AND all four mandatory slice CV point estimates (`min_G >= 6.0: −0.279`, `accel >= 0.05: −0.296`, `ell2 < 570: −0.033`, `NSS-clean: −0.035`).
- **`T2_SMALL_MIRA_NULL = True`** (note: `1/30` Gate 4, `med G = 10.6`, so radius and gate/magnitude remain confounded in T2).
- **`T3_PSF_TRIGGER = False`, `T3_QUIET_SMALL_OK = True`:** `G4_QUIET_RED_SMALL` stays low (`med = 0.085 mas, CV = −0.426`), weakening a uniform large Gate-4 × red PSF floor as the sole explanation; however, `G4_QUIET_RED_LARGE` shows a nominal excess of its own (`emp_p = 0.0033, med = 0.143 mas`), so instrumental contributions are not excluded in general.
- **`T4a_QUIET_RADIUS_SCALING = False`:** Overlap `MW(QL > QS) p = 0.183`, `SVD partial ρ(Quiet-100) = +0.140 [−0.045, +0.312] (p = 0.174)`.
- **`T4b_MIRA_GT_QUIET_MATCHED = False`:** Passed `MW(ML > QS)` in overlap `G [7, 8.7], BP−RP >= 4.8, Gate 4` (`0.387 vs 0.087 mas, p = 1.39e-4`), `MW(ML > QL)` matched `θ >= 1.7, BP−RP >= 4.8, G [6, 8.7], Gate 4` on `σ_2D` (`0.523 vs 0.125 mas, p = 0.00825`), and dust-matched `r25_12 ∈ [0.405, 0.592]` (`0.425 vs 0.123 mas, p = 0.0194`); **failed** normalized ratio `σ_2D/θ_IR` (`0.167 vs 0.052, p = 0.01147 >= 0.01`) and common-support Gate-4 (`N = 119`) `SVD partial ρ(is_mira | θ, G, BP, n_tr) = +0.221 [+0.001, +0.424] (p = 0.0176 >= 0.01)`. Within `G4_FRESH_LARGE_MIRA`, `SVD partial ρ(col_span | θ, G, n_tr) = −0.0023 (p = 0.988)` (`AMP_CONFOUNDED = False`), whereas in `large_mira_50_only` working hierarchical regression, `G_span_95_5` was nominally positive (`+0.223 [+0.011, +0.486], p = 0.040`) and ungated.
- **`T5_MIRA_OK = False`:** Working hierarchical `γ = +1.394 (p = 2.27e-6)` on `Mira-79` and `+1.392 (p = 3.59e-6)` on `Large-Mira-49` (both at `τ = 0.005` floor), while `5,000`-bootstrap `SVD Δρ` passed vs `sfov` (`+0.456`) and `svcom` (`+0.513`) but **failed vs `jit_sum` (`+0.263 [−0.099, +0.596]`) and `A1_al` (`+0.278 [−0.092, +0.576]`)**.
- **Strictly Post-Unblinding Exploratory Diagnostic (Cannot Amend Locked Verdict):** Splitting `G4_FRESH_LARGE_MIRA` at P3-v3's `θ_R = 2.0 mas` boundary yields `θ_R < 2.0 mas` (`N = 25`, med `1.62 mas`: `med σ_2D = 0.155 mas, emp_Z = +1.79, CV_HL = −0.987 [−1.72, −0.43]`) versus `θ_R >= 2.0 mas` (`N = 24`, med `2.86 mas`: `med σ_2D = 0.597 mas [0.191 × θ_IR], emp_Z = +7.19, CV_HL = +1.750 [+0.052, +5.270]`), generating a hypothesis for future targeted work without altering P3-v4's locked verdict.

---

## 3. Mandatory Verbatim Caveats (Both Blind R2 Referees)

> [!CAUTION]
> All 10 caveats below are printed **verbatim** as required by both independent blind R2 auditors.

### Claude Opus R2 Mandatory Verbatim Caveats
- "The locked replication test (T1) failed on five separate cross-validation sub-conditions; in-sample significance has no out-of-sample predictive support."
- "The between-star scatter in all hierarchical fits sits at its floor (τ = 0.005 dex), so the reported γ p-values are likely overstated; five stars have unresolved profile-over-optimum gaps of up to 0.96 in log-likelihood."
- "The σ2D excess is not component-specific against along-scan jitter or A1, and quiet Gate-4 giants with large radius proxies show a nominal excess of their own (p = 0.0033), so instrumental contributions are not excluded."
- "G_span is nominally positive within large Miras (p = 0.040) and was not gated; an amplitude or bright-star calibration confound remains open."
- "The θ_R ≥ 2.0 mas split was done after unblinding and can only generate hypotheses; it does not change the locked verdict."

### ChatGPT `gpt-6.1-sol` R2 Mandatory Verbatim Caveats
- “The locked confirmatory verdict is INCONCLUSIVE_OR_CONFOUNDED.”
- “The mid-IR predictor is a flux-derived radius proxy, not an independently measured photospheric radius.”
- “AMP_CONFOUNDED=False does not establish absence of amplitude-related calibration confounding.”
- “emp_Z is a standardized simulation statistic, not Gaussian discovery significance; p≈5×10⁻⁵ is the 20,000-draw Monte Carlo resolution floor.”
- “The post-unblinding radius split is exploratory and cannot amend the locked verdict.”

---

## 4. Complete Synthesis Across the Four-Study Classical Gaia DR4 Program (`N = 800` Unique Fresh Stars)

| Study (DDRA Seq) | Fresh Stars (`0` Overlap) | Primary Question Tested | Audited Blind R2 Verdict | Key Scientific & Methodological Takeaway |
|---|---:|---|---|---|
| **P3-v1** (`seq 155–156`) | 266 | Color-matched & nested-REML Mira 2D test | `INCONCLUSIVE` | Identified Gate-4/brightness/2MASS-saturation confounding in bright Miras. |
| **P3-v2** (`seq 159–160`) | 155 | Strictly ungated (`G ≥ 11`) & 2MASS-`A` O-rich Miras | `NEGATIVE / INSTRUMENTAL_BARRIER_DIAGNOSED` | All 3 gates failed; discovered a visit-specific opposite-sign `PFOV−FFOV` oscillation (`ρ = −0.487, 129/130 < 0, p = 1.9e-37`) that suppressed transit-level 7p 2D GP. |
| **P3-v3** (`seq 163–164`) | 200 | Bivariate FOV-resolved covariance + hardware TDI gates + AKARI/IRAS mid-IR radii | **Split R2** (Opus: `ACCEPT w/ caveats` [Check 1 `p=0.014` PASS]; GPT-6.1: `DOWNGRADE`) → DDRA capped at `INCONCLUSIVE_OR_CONFOUNDED` | Strong model-conditional 2D excess in `θ_R ≥ 2.0 mas` Miras (`med 0.505 mas, CV_HL +3.13, 1-Gate Z=+6.65, Gate-4 partial ρ=+0.553`); left Gate-4 × red PSF & mechanism open. |
| **P3-v4** (`seq 167–168`) | 179 | Fresh Gate-4 ultra-red quiet giants (`N=100`) vs fresh Miras (`N=79`) + 4-table NSS | **Unanimous R2:** `INCONCLUSIVE_OR_CONFOUNDED` (`REPLICATION_NOT_ACHIEVED`) | Weakens a uniform large Gate-4×red PSF floor (`Quiet-Small 0.085 mas`, matched `Mira 0.523 vs Quiet-Large 0.125 mas, p=0.0082`) and clears catalogued NSS/VIM, but full-arm CV failed 5 sub-conditions, component specificity vs jitter/A1 failed, and **physical mechanism remains unresolved** without direct interferometry (VLTI/PIONIER/GRAVITY) or dedicated bright-variable PSF calibration. |

---

## 5. Archival Provenance & DDRA Cryptographic Receipt

- **Immutable Dual Audit Bundle (all 4 verbatim blind R1 + R2 reviews & manifest):** [P3_V4_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_mira_p3v4_20261208/P3_V4_R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md) (`SHA-256 = 70fd4555...`)
- **SHA-256 Artifact Manifest & Independent Lock Digest:** [MANIFEST_P3_V4_GATE4_MECHANISM.sha256](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_mira_p3v4_20261208/MANIFEST_P3_V4_GATE4_MECHANISM.sha256), [P3_V4_LOCK_SHA256.txt](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_mira_p3v4_20261208/P3_V4_LOCK_SHA256.txt)
- **Locked Results & Blind R2 Referee Reports:** [05_locked_p3v4_results.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_mira_p3v4_20261208/05_locked_p3v4_results.json), [r2_audit_claude_opus.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_mira_p3v4_20261208/r2_audit_claude_opus.md), [r2_audit_chatgpt_gpt61.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_mira_p3v4_20261208/r2_audit_chatgpt_gpt61.md)
- **DDRA Ledger Receipt:** [ddra_p3v4_gate4_mechanism_receipt.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_mira_p3v4_20261208/ddra_p3v4_gate4_mechanism_receipt.json) — `gaia_dr4_p3v4_gate4_ultrared_mechanism_v1`, `seq 167–168`, `chain_head = 5f1bef5e2d40ad6662e07b5856974a9dcc9d5c5899676bfc4c2beef887859f8b`, `ddra feedback verify` → `passed: true, entries: 168, issues: []`.
