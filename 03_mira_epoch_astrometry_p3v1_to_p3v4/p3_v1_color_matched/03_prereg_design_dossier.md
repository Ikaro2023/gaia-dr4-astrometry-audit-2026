# Pre-Unblinding Design Dossier: Color-Matched & Geometric Gaia DR4 P3 Mira Convection Test

**Status:** STRICTLY BLIND TO ASTROMETRY — ZERO Gaia DR4 astrometric coordinates, residuals, RUWE cuts, or GP scores have been fetched or inspected for ANY star in this study!
**Scope:** Strictly classical observational astrophysics & statistical model comparison (zero quantum framing).
**Purpose:** Resolve every single flaw identified in the Round-2 audit of the exploratory 29-star P3 pilot (where `col_span` alone separated 17 Miras from 12 Cepheids with `AUC = 1.0`, `M2` was misspecified via formal-error WLS instead of joint-jitter GLS causing `M2−M0 = −4.14`, `M3` was never compared against a 1D spacecraft-AL GP, and optimizer non-determinism caused up to `12.36` LPD drift across reruns).

---

## 1. Zero-Overlap Independent Cohort Construction (100% Photometry & 2MASS Metadata Only)

All 42 `source_id`s from `gaia_dr4_frontiers_20261207/data/prog3_ep_ast_raw.parquet` were strictly excluded (`overlap = 0`).
All `266` retained candidates were confirmed present in `Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample` (via `source_id`-only presence check; zero astrometric columns read), matched to `2MASS II/246/out` (`J, H, K_s` → independent IR surface-brightness angular radius $\theta_R = 0.5 \cdot 10^{0.5170 + 0.2755\,\mathrm{clip}(J-K_s, 0.6, 2.5) - 0.2 K_s}$ via Kervella+2004), and matched to `Gaia/gdr4/Photometry/EpochPhotometry` (`>= 25` transits with both `G` and `BP−RP`, zero astrometry read). No RUWE cut was applied (`ipd_frac_multi_peak <= 5`, `astrometry_origin == 'all_source_astrometry'`, `matched_transits >= 35`).

| Independent Pool (0 overlap with old 42) | $N$ | med $G$ | med $BP-RP$ | `col_span` (p95−p05) q10/50/90 | med `G_span` (p95−p05) | 2MASS $\theta_R$ [mas] q10/50/90 |
|---|---:|---:|---:|---|---:|---|
| `NEAR_MIRA` (`plx>=0.65`, `ampG>=0.7`, $\theta_R\ge 0.75$) | 99 | 8.63 | 5.44 | `[1.25, 2.05, 2.94]` | 2.44 | `[1.003, 1.735, 3.460]` |
| `FAR_MIRA` (`plx<=0.40`, `ampG>=0.7`, $\theta_R\le 0.60$) | 75 | 10.41 | 4.71 | `[1.76, 2.43, 2.89]` | 2.31 | `[0.247, 0.416, 0.574]` |
| `NEAR_SRV` (`plx>=1.0`, `ampG 0.25–0.7`, $\theta_R\ge 0.80$) | 11 | 6.79 | 3.65 | `[0.51, 0.61, 0.76]` | 0.72 | `[0.987, 1.531, 2.752]` |
| `FAR_SRV` (`plx<=0.35`, `ampG 0.25–0.7`, $\theta_R\le 0.45$) | 20 | 10.01 | 3.13 | `[0.45, 0.68, 1.01]` | 0.82 | `[0.182, 0.274, 0.392]` |
| `RED_CEPHEID` (`BP-RP>=2.2`, `ampG>=0.22`, $\theta_R\le 0.35$) | 61 | 11.92 | 3.03 | `[0.23, 0.28, 0.37]` | 0.61 | `[0.097, 0.156, 0.244]` |

**Key structural finding BEFORE unblinding:** Even the reddest, highest-amplitude Cepheids in Gaia DR4 (`BP−RP = 3.03`) have `col_span_95_5` only `0.23–0.37 mag`, whereas Miras have `1.25–2.94 mag` (TiO bands). Therefore, **Miras vs. Cepheids can NEVER be matched on `col_span`**. By contrast, **Nearby Large-$\theta_R$ Miras vs. Distant Small-$\theta_R$ Miras** share the exact same pulsation class, ultra-red `BP−RP`, large `col_span`, and large `G_span` (indeed `FAR_MIRA` has slightly *higher* raw `col_span`!), while differing by a factor of `2.4×–4.2×` in independent 2MASS angular radius $\theta_R$.

### Proposed Locked Sub-Cohorts (1-to-1 Hungarian Matching WITHOUT Replacement)
- **Arm A1-Primary (`N = 22` matched Mira pairs = `44` stars):** `NEAR_MIRA` ($\theta_R \ge 0.85$) vs `FAR_MIRA` ($\theta_R \le 0.58$) under hard calipers `|ΔG| <= 0.95`, `|Δ(BP-RP)| <= 0.85`, `|Δcol_span| <= 0.65`, `|ΔG_span| <= 0.90`.
  - Balance BEFORE unblinding: `col_span` AUC = `0.457` (2.17 vs 2.32), `G_span` AUC = `0.607` (2.47 vs 2.22), `med_bprp` AUC = `0.702` (5.36 vs 4.81), `med_G` AUC = `0.221` (9.25 vs 9.92), `theta_R` AUC = `1.000` (1.23 vs 0.51 mas, 2.43× ratio).
- **Arm A1-Tight Sensitivity (`N = 14` pairs = `28` stars):** Hard calipers `|ΔG| <= 0.75`, `|Δ(BP-RP)| <= 0.75`, `|Δcol_span| <= 0.65`, `|ΔG_span| <= 0.85` → `med_G` 9.73 vs 9.98 (`Δ = 0.25 mag`), `col_span` AUC = `0.408`, `G_span` AUC = `0.526`, `theta_R` 1.28 vs 0.52 mas (2.44×).
- **Arm A2 (Color- & Variability-Exact Miras, `N = 47` pairs = `94` stars):** `|Δ(BP-RP)| <= 0.60`, `|Δcol_span| <= 0.45`, `|ΔG_span| <= 0.60` (`theta_R` 1.37 vs 0.41 mas, 3.38×), paired with regression adjustment for `med_G`.
- **Arm B (Compact & Small-$\theta_R$ Controls):** `61 RED_CEPHEID` + `20 FAR_SRV` vs `11 NEAR_SRV` (matched `col_span ~ 0.61–0.68`, `BP−RP ~ 3.1–3.7`, `theta_R` 1.53 vs 0.27 mas!).
- **Arm C (Full Continuous Independent LPV Ladder, `N = 205` LPVs):** Multivariable regression & partial Spearman correlation of **2D-sky GP amplitude $\hat{\sigma}_{\text{2D,sky}}$** AND **$\Delta\text{LPD}(\text{M3\_2D\_SKY} - \text{M3\_1D\_AL})$** against independent 2MASS $\log_{10}\theta_R$ controlling simultaneously for `(med_G_ep, med_bprp_ep, col_span_95_5, G_span_95_5, n_tr)`.

---

## 2. Proposed Models & Exact Reproducible Inference Engine (Contiguous 5-Fold Time-Blocked CV)

On every star (requiring `>= 25` matched transits with valid AGIS AL astrometry + instantaneous `G(t)` and `(BP−RP)(t)`), we fix ALL `05b` bugs:
- **Exact Joint GLS + Marginal Likelihood in EVERY model** (no more `1/s_tr^2` WLS blowup on `M0`/`M2`!): For any design matrix $X$ and covariance $K(\theta)$, $\hat{\beta}_{\text{GLS}} = (X^T K^{-1} X + \Lambda)^{-1} X^T K^{-1} y$ (with weak ridge $\lambda = 10^{-4}$ ONLY on standardized nuisance columns, zero ridge on 5p astrometry), evaluated inside the exact marginal log-likelihood!
- **Deterministic multi-start optimization:** Evaluate a fixed `4 × 4 × 3` coarse grid over $(\log A, \log\ell, \log j)$ with $\ell \in [20, 1200]\text{ d}$, then run deterministic `L-BFGS-B` from the top-3 grid points. Explicitly assert bit-for-bit reproducibility (`max |ΔLPD| < 1e-9`) across two independent runs!
- **7 Models on identical 5-fold contiguous time blocks:**
  1. **`M0`:** 5p astrometry + white jitter $j_0$ (exact GLS).
  2. **`M2_chrom`:** 5p + linear chromaticity (`dcol * cf_al`, `dcol`) + white jitter (exact GLS).
  3. **`M2_full`:** 5p + chromaticity (`dcol * cf_al`, `dcol`, `dcol^2 * cf_al`) + brightness (`dG`, `dG^2`) + Gaia gate-step indicators (`G < {7.5, 8.8, 10.0, 11.0, 12.0}` active if `>= 5` transits on both sides) + white jitter (exact GLS).
  4. **`M3_1D_AL` (Spacecraft-AL Instrumental GP Control):** `M2_full` mean + **1D time-only Matérn-3/2 GP** $k_{\text{Matérn-3/2}}(|t_i-t_j|; A, \ell)$ (NO $\cos(\psi_i - \psi_j)$!), exact same 3 hyperparameters $(A, \ell, j)$.
  5. **`M3_2D_SKY` (Astrophysical 2D Sky-Fixed Convection GP):** `M2_full` mean + **2D sky-projected Matérn-3/2 GP** $k_{\text{Matérn-3/2}}(|t_i-t_j|; A, \ell)\cos(\psi_i - \psi_j)$, exact same 3 hyperparameters $(A, \ell, j)$.
  6. **`M3_SHUFFLE` (Geometric Scan-Angle Permutation Null):** Identical to `M3_2D_SKY`, except scan angles $\psi_i$ inside the GP kernel ONLY (NOT in the 5p astrometry design matrix!) are deterministically permuted across transits (averaged over 5 fixed seeds).
  7. **`M1_kepler` (Secondary Orbit Comparison):** `M2_full` mean + Keplerian orbit fit on training folds with joint-jitter GLS + mild Thiele–Innes ridge so orbits cannot catastrophically extrapolate on small folds.

---

## 3. Proposed Pre-Registered Primary & Secondary Gates (ALL Two-Sided Tests!)

- **Primary Gate G-GEOM (Within-Star Sky-vs-Spacecraft Geometric Proof on `NEAR_MIRA`, $N=99$):**
  - `ΔLPD(M3_2D_SKY − M3_1D_AL)` must be significantly positive on `NEAR_MIRA` (two-sided Wilcoxon $p < 0.001$, median `> +2.0`, fraction `> 0` at least `70%`) AND `ΔLPD(M3_2D_SKY − M3_SHUFFLE) > 0` (two-sided Wilcoxon $p < 0.001$).
  - *Why:* If the Mira GP excess were unmodeled nonlinear chromaticity, gate-step drift, or pulsation-phase AL systematics, `M3_1D_AL` (identical 3 parameters, no `cos(Δψ)`) would beat or match `M3_2D_SKY`.
- **Primary Gate G-MATCH (Matched-Covariate Within-Class $\theta_R$ Test on Arm A1-Primary, $N=22$ pairs, and Arm A1-Tight, $N=14$ pairs):**
  - On **Arm A1-Primary** (`22` matched Mira pairs where `col_span` favors FAR Miras, `AUC = 0.457`), `NEAR_MIRA` must significantly exceed matched `FAR_MIRA` in **BOTH**:
    1. Paired `ΔLPD(M3_2D_SKY − M2_full)` (two-sided paired Wilcoxon $p < 0.01$), AND
    2. Paired **full-sample 2D-sky GP amplitude** $\hat{\sigma}_{\text{2D,sky}} = \sqrt{2}\,A_{\text{sky}}$ (two-sided paired Wilcoxon $p < 0.01$), with directionally consistent positive effect in Arm A1-Tight (`14` pairs).
  - AND check **specificity** on compact `RED_CEPHEID` (`N=61`): fraction with `ΔLPD(M3_2D_SKY − M3_1D_AL) > 5` must be `<= 10%` (two-sided test, zero post-hoc threshold switching).
- **Primary Gate G-SCALE (Continuous 2MASS Angular-Radius Scaling Controlling for ALL Photometric Confounders, Arm C, $N=205$ LPVs):**
  - In multivariable OLS of $\log_{10}\hat{\sigma}_{\text{2D,sky}}$ (for stars with positive sky GP support `ΔLPD(M3_2D_SKY − M3_1D_AL) > 0` AND across ALL 205 LPVs using $\log_{10}(\hat{\sigma}_{\text{2D,sky}} + 0.01)$ to avoid selection bias!) on `log10(theta_R_2mass)` + `med_G_ep` + `med_bprp_ep` + `col_span_95_5` + `G_span_95_5` + `log10(n_tr)`:
    - Partial slope $\beta(\log_{10}\theta_R)$ must be **strictly positive** with two-sided $p < 10^{-4}$ (and near physical expectation $\sim 0.5\text{–}1.2$), AND partial Spearman $\rho(\hat{\sigma}_{\text{2D,sky}}, \theta_R \mid G, BP-RP, \text{col\_span}, G\text{\_span}) > 0.30$ ($p < 10^{-4}$).

---

## Questions for Blind Pre-Unblinding Review (Please be ruthless and concise!)

1. **Remaining Confounds in Arm A1 / Arm C:** Notice in Arm A1-Primary (`22` pairs), `med_G` still differs by `0.68 mag` (9.25 vs 9.92, AUC 0.22) and `med_bprp` by `0.55 mag` (5.36 vs 4.81, AUC 0.70). Could Gaia's bright-star gate transitions (`G ~ 8.8–10.0`) or `med_bprp` difference STILL fake BOTH `G-GEOM` (`M3_2D_SKY > M3_1D_AL`) AND `G-MATCH` (`NEAR > FAR`)? What exact extra control or diagnostic should we lock into the pre-registration BEFORE unblinding?
2. **Subtle Statistical / Modeling Traps in `M2_full`, `M3_1D_AL`, `M3_2D_SKY`, `M3_SHUFFLE`:**
   - Check the **5p astrometry + GP degeneracy**: does a 2D sky-fixed GP with long $\ell \sim 1200\text{ d}$ partially absorb parallax/proper-motion/acceleration, or does `M3_1D_AL` vs `M3_2D_SKY` have an unfair asymmetry because 5p astrometry is ALREADY projected onto $\sin\psi, \cos\psi$?
   - Check **`M3_SHUFFLE`**: when you permute $\psi_i$ in $K_{ij} = k(|t_i - t_j|)\cos(\psi_{\pi(i)} - \psi_{\pi(j)})$, is that matrix ALWAYS positive semi-definite? (Yes: $\cos(a-b) = \sin a\sin b + \cos a\cos b$ is rank-2 PSD, and Hadamard product of PSD matrices is PSD!) Still, is permuting $\psi_i$ a fair null, or does it break true time-angle coupling of Gaia's scanning law?
   - Should the **primary endpoint of Arm A1** be `ΔLPD(M3_2D_SKY − M3_1D_AL)` (pure geometric sky excess) instead of (or alongside) `ΔLPD(M3_2D_SKY − M2_full)`?
3. **Binary Contamination Alternative:** Remember that **unresolved binaries** ALSO produce sky-fixed 2D motion (`cos(Δψ)`)! Could a higher fraction of resolved-amplitude binaries in `NEAR_MIRA` (closer distance $d \implies$ larger angular orbit $a/d$!) explain `NEAR_MIRA > FAR_MIRA` in `M3_2D_SKY − M3_1D_AL` even without convection?! How should we explicitly test and distinguish **convection vs. binary orbital motion** in the locked protocol (e.g., `M3_2D_SKY` vs `M1_kepler`, characteristic timescale $\ell$ vs pulsation period, AND `FAR_MIRA` vs `NEAR_MIRA` distribution shape — binaries affect ~10–30% of stars whereas convection affects >80% of Miras!)?
4. **Gate Tightening / Sign-off:** Give exact recommended adjustments to the pre-registration lock so that once locked and SHA-256 hashed, the result — whether **PASS** or **FAIL** — will be completely clean and immune to post-hoc criticism!
