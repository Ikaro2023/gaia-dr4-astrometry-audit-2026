# Phase-8 Neutral Verification Dossier: Standalone `gaia_dr4_bright_red_zp_chain_v4`

**Purpose:** Independent adversarial audit of standalone method `gaia_dr4_bright_red_zp_chain_v4` under pre-registration lock `pre_registration/PHASE8_ZPV4_STANDALONE_LOCK.json` (git-committed BEFORE execution at commit `6abffdcbad8936a717c74112241f1f5d78a2632d`). Zero coupling to any other method.

---

## 1. Provenance, Lock & Offline Replay Architecture

- **Pre-execution lock commit:** `6abffdcbad8936a717c74112241f1f5d78a2632d` (parent `aa3137f3a67500a9333f58898364c3483bc74067`)
- **Frozen standalone lock:** `pre_registration/PHASE8_ZPV4_STANDALONE_LOCK.json` (`SHA-256: 0e86e68f902bb5e3...`)
- **Frozen execution script:** `scripts/56_p8_zp_v4_multihemisphere_qualified.py` (`SHA-256: 8e854403a73c8187...`)
- **Complete manifest:** `MANIFEST_P8.sha256` — **16/16 entries ALL git-committed** (including all 6 upstream raw input Parquets, all 4 new Phase-8 output Parquets, locked script, helper library, results JSON, and figure).
- **100% Self-Contained Offline Replay:** `scripts/56_p8_zp_v4_multihemisphere_qualified.py --offline --out <tmp.json>` reads **zero** Phase-4/6/7 JSON result files and recomputes the entire `results/p8_zp_v4_multihemisphere_qualified.json` directly from git-committed raw Parquets in ~0.3 s.
- **Lineage Disclosure:** Adaptive progression `ZP-v1 (Phase 3–4) -> ZP-v2 (Phase 6, PROVISIONAL) -> ZP-v3 (Phase 7, PROVISIONAL) -> ZP-v4 (Phase 8, standalone fresh lock)`.

---

## 2. Exact Measurements & Locked Gate Table (`results/p8_zp_v4_multihemisphere_qualified.json`)

### 2.1 Schema, Reliability & Sample Precision (`Z1`)
| Dataset (100% Complete Retrieval, Zero `TOP` Cap, Zero PLX Cut) | `N_valid` | `astrometric_params` | `non95` / `null` | `unreliable_astrometry != False` | `N_mid` (PM-cut) | `N_faint` (PM-cut) | Field-Matched Bridge `Δϖ` (μas) | `χ²/dof` |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| **Bridge A: 7-GC Outer Halo** (4 North + 3 South, `BP-RP ∈ [0.40, 0.95]`) | 51,286 | `{95: 51286}` | 0 / 0 | 0 | 2,918 | 46,304 | **`-1.25 ± 0.90`** | 2.36 |
| **Bridge B: 6-LMC Antipodal** (`r=0.70°`, `BP-RP ∈ [0.15, 0.90]`, red clump excluded) | 39,475 | `{95: 39475}` | 0 / 0 | 0 | 11,219 | 21,416 | **`+1.42 ± 0.89`** | 1.21 |
| **Bridge C: 4-SMC Antipodal** (`r=0.75°`, `BP-RP ∈ [0.15, 0.90]`, 21° from LMC) | 19,685 | `{95: 19685}` | 0 / 0 | 0 | 7,335 | 8,601 | **`+0.32 ± 1.91`** | 2.73 |
| **Bridge D: All-Sky Blue WB** (12/12 pix, recomputed from Parquet) | 2,378 | `{95: 2378}` | 0 / 0 | 3 | — | 1,243 (`[0.15,1.15]`) / 1,101 (`[0.15,0.90]`) / 621 (`[0.40,0.95]`) | **`-4.77 ± 3.17`** / `-4.96 ± 3.34` / `-1.60 ± 4.69` | 1.00 |

- **Equal-weight & unclipped sensitivity:**
  - 7-GC: `EQ = -2.89 ± 1.99`, `Unclipped = -0.79 ± 0.97`, `|δν_eff|<0.05 = -0.79 ± 0.89 μas`.
  - LMC `[0.15, 0.90]`: `EQ = +1.29 ± 1.01`, `Unclipped = +1.30 ± 0.94`, `|δν_eff|<0.05 = +3.07 ± 1.03`, **exact WB-colour-reweighted = `+1.01 ± 1.01 μas`**; fine colour bins: `[0.15,0.40]` (`N=15,430`) `+1.23 ± 1.25`, `[0.40,0.65]` (`N=2,427`) `-1.20 ± 2.42`, `[0.65,0.90]` (`N=3,561`) `+3.52 ± 1.78 μas`.
  - SMC `[0.15, 0.90]`: `EQ = +0.87 ± 1.95`, `Unclipped = +0.42 ± 2.02`, `|δν_eff|<0.05 = +0.47 ± 2.11`, **exact WB-colour-reweighted = `-1.94 ± 1.91 μas`**; fine colour bins: `[0.15,0.40]` (`N=1,129`) `-3.93 ± 3.15`, `[0.40,0.65]` (`N=720`) `-0.62 ± 3.11`, `[0.65,0.90]` (`N=6,746`) `+1.15 ± 2.59 μas`.
- **Gate Z1:** `True` (all 3 fresh datasets 100% `ap=95`, 0 `unreliable`, all N and SE bounds met).

### 2.2 First-Principles Gaia DR4 6p `parallax_pseudocolour_corr` (`δν_eff`) Covariance Audit
Comparing observed WLS `d(plx)/d(δν_eff)` against exact formal 6-parameter covariance expectation `b_cov_null = Σ w_i (sign · r_{ϖ,ν,i} σ_{ϖ,i} σ_{ν,i}) / Σ w_i (δν_i − μ_w)²`:
- **7-GC Turnoff MS (`N = 46,008`, `med_r = +0.042`):** `b_obs = +164.0 ± 20.6` (`+7.95σ`), `b_cov_null = +158.7` → excess **`+5.2 ± 20.6 (+0.25σ)`**.
- **LMC Blue MS (`N = 21,416`, `med_r = +0.063`):** `b_obs = +158.7 ± 22.5` (`+7.07σ`), `b_cov_null = +182.4` → excess **`-23.6 ± 22.5 (-1.05σ)`**.
- **SMC Blue MS (`N = 8,605`, `med_r = +0.040`):** `b_obs = +122.9 ± 39.4` (`+3.12σ`), `b_cov_null = +118.0` → excess **`+4.9 ± 39.4 (+0.12σ)`**.
- **All-Sky Blue WB (`N = 1,101`, `med_r = +0.037`, `sign = -1`):** `b_obs = +178.2 ± 127.1` (`+1.40σ`), `b_cov_null = -139.0` → excess **`+317.3 ± 127.1 (+2.50σ)`** (borderline WD-specific pseudocolour sensitivity worth noting).

### 2.3 Colour-Matched Red-Clump-Free WD-vs-MS Convergence (`Z2`) & Fresh Sky/Crowding Stability (`Z3`)
- **Z2 comparisons (all red-clump-free, `BP-RP ≤ 0.95`):**
  - `WB[0.15, 0.90] − 7GC[0.40, 0.95]`: **`-3.71 ± 3.46 μas` (`-1.07σ`, `se = 3.46 ≤ 4.5`)**
  - `WB[0.15, 0.90] − LMC[0.15, 0.90]`: **`-6.37 ± 3.46 μas` (`-1.84σ`, `se = 3.46 ≤ 4.5`)** (colour-reweighted: `-5.96 ± 3.49`, `-1.71σ`)
  - `WB[0.15, 0.90] − SMC[0.15, 0.90]`: **`-5.28 ± 3.85 μas` (`-1.37σ`, `se = 3.85 ≤ 4.5`)** (colour-reweighted: `-3.02 ± 3.85`, `-0.78σ`)
  - `WB[0.40, 0.95] − 7GC[0.40, 0.95]`: **`-0.35 ± 4.78 μas` (`-0.07σ`)** (exact identical colour box!)
  - Joint 100% WD-free All-MS (`7-GC + LMC + SMC`): **`+0.12 ± 0.90 μas`** (`χ²/dof = 2.24`); `WB[0.15, 0.90] − Joint All-MS = -5.08 ± 3.46 μas (-1.47σ)`.
  - **Gate Z2:** `True`.
- **Z3 fresh multi-hemisphere, multi-galaxy & crowding stability (zero Phase-6 reuse):**
  - **North 4-GC (`-1.03 ± 2.65`) vs South 3-GC (`-1.28 ± 1.09`):** **`+0.26 ± 2.86 μas (+0.09σ)`**
  - **LMC (`+1.42 ± 0.89`) vs SMC (`+0.32 ± 1.91`):** **`+1.09 ± 2.11 μas (+0.52σ)`**
  - **GC outer-halo crowding null (inner half `-2.51 ± 1.22` vs outer half `-0.06 ± 0.96`):** **`-2.46 ± 1.55 μas (-1.58σ)`**
  - **Gate Z3:** `True`.

### 2.4 Non-Circular Absolute Geometric EB Checks (`Z4`)
Zero parallax cut applied; antipodal field means with honest inter-field scatter SE plus `5.85 μas` regional ESA DR4 spatial covariance floor:
- **LMC Mid (`+22.71 ± 0.44 μas`) vs Pietrzyński+2019 (`20.16 ± 0.22`):** `+2.55 ± 5.87 μas` (**`+0.43σ`**)
- **SMC Mid (`+19.79 ± 0.26 μas`) vs Graczyk+2020 (`16.02 ± 0.12`):** `+3.77 ± 5.86 μas` (**`+0.64σ`**)
- **LMC − SMC (`+2.92 μas`) vs true (`+4.14 ± 0.25`):** `-1.22 ± 8.29 μas` (**`-0.15σ`** with two-patch `√2 × 5.85` floor; `-2.1σ` without spatial floor)
- **Gate Z4:** `True`.

### 2.5 Self-Contained ZP-v4 Chain & External Non-Gaia Validation (`Z5`)
Recomputed directly from committed raw Parquets: `bright_wb_2d = -2.83 ± 1.05 μas`, Milliquas `QSO G-slope = +0.63 ± 3.19 μas/mag`, `Stassun+2016` clean EBs (`3.5-MAD N=45: implied zp_off = +3.58 ± 9.61`, `Unclipped N=54: +5.95 ± 11.76`, `5.0-MAD: +3.58 ± 9.61`, `2.5-MAD: +4.63 ± 9.63`), `Groenewegen+2021` clean high-prec VLBI (`e_vlbi < 0.10, N=8, χ²/dof=1.61: +36.13 ± 19.56`) and bright `G<13` VLBI (`N=46, χ²/dof=15.17: +15.16 ± 51.03`):

| ZP-v4 Chain Variant | `G_eff` | `z_QSO(G_eff)` | Bridge `Δϖ` | `zp_off` (meas / tot w/ 5.85) | vs EB 3.5-MAD | vs EB Uncl. | vs VLBI `e<0.10` | vs VLBI `G<13` | SH0ES `H_0` **sensitivity only** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **All-Sky Blue WB `[0.15, 1.15]`** | 18.11 | `-6.59 ± 3.10` | `-4.77 ± 3.17` | **`+14.19 ± 4.56 / ±7.42`** | `+0.87σ` | `+0.59σ` | `-1.05σ` | `-0.02σ` | `76.17 ± 1.56` |
| **100% WD-Free 7-GC `[0.40, 0.95]`** | 18.25 | `-6.50 ± 3.18` | `-1.25 ± 0.90` | **`+10.58 ± 3.47 / ±6.80`** | `+0.59σ` | `+0.34σ` | `-1.23σ` | `-0.09σ` | `75.60 ± 1.47` |
| **100% WD-Free LMC+SMC `[0.15, 0.90]`** | 18.60 | `-6.27 ± 3.64` | `+1.22 ± 0.81` | **`+7.88 ± 3.87 / ±7.02`** | `+0.36σ` | `+0.14σ` | `-1.36σ` | `-0.14σ` | `75.18 ± 1.48` |
| **100% WD-Free ALL-MS (`7-GC+LMC+SMC`)** | 18.50 | `-6.34 ± 3.48` | `+0.12 ± 0.90` | **`+9.05 ± 3.74 / ±6.94`** | `+0.46σ` | `+0.23σ` | `-1.30σ` | `-0.12σ` | `75.36 ± 1.48` |
| **Grand 4-Bridge Combined** | 18.50 | `-6.34 ± 3.48` | `-0.04 ± 0.88` | **`+9.21 ± 3.74 / ±6.94`** | `+0.47σ` | `+0.24σ` | `-1.30σ` | `-0.12σ` | `75.39 ± 1.48` |

- **Gate Z5:** `True`. **All 5 locked gates (`ALL_5_GATES_PASS`):** `True`.

---

## 3. Explicit Weaknesses & Nuances Surfaced for Adversarial Scrutiny

1. **Inter-bridge and intra-system dispersion (`χ²/dof ≈ 2.2–2.7`):** `7-GC` (`-1.25 ± 0.90`) vs `LMC` (`+1.42 ± 0.89`) differs by `2.67 ± 1.27 μas` (`2.11σ`, driving `χ²/dof = 2.24` across the 3 MS bridges). Within 7-GC, `Omega Cen` is `-3.25 ± 1.02` vs `47 Tuc` `-0.03 ± 0.89` (`χ²/dof = 2.36`), and within SMC, E/W (`+3.09, +5.24`) vs N/S (`-2.07, -2.76`) yields `χ²/dof = 2.73`. All combined SEs inflate by `√(χ²/dof)`.
2. **All-Sky Blue WB (WD) residual offset & `δν_eff` slope:** `WB[0.15, 0.90]` (`-4.96 ± 3.34`) sits `-5.08 ± 3.46 μas` (`-1.47σ`) below `Joint All-MS` (`+0.12 ± 0.90`), and shows a `+2.50σ` residual excess in `d(dplx)/d(δν_eff)` after formal 6p covariance (`+317 ± 127 μas/μm⁻¹`), plus `3/2,378` WBs have `unreliable_astrometry != False`. Thus Z2 shows statistical compatibility (`< 2.5σ` at `se = 3.46–3.85 μas`), not a formal sub-2 μas equivalence proof for WDs.
3. **Magellanic absolute positive offsets (`+2.55`, `+3.77 μas`):** Both LMC and SMC Mid parallaxes sit positively above geometric EB truth on pure inter-field error alone (`+5.8σ` / `+14.5σ`), passing Z4 because of the adopted `5.85 μas` ESA DR4 regional spatial covariance floor.
4. **GC crowding-gradient null test (`-1.58σ`):** Inner half of the GC outer annuli is `-2.51 ± 1.22` vs outer half `-0.06 ± 0.96` (`-2.46 ± 1.55 μas`, `-1.58σ`), passing `< 2.5σ` but slightly negative in the denser half (driven largely by Omega Cen).
5. **External bright-star precision:** `Stassun+2016` EBs (`±9.6 / ±11.8 μas`) and `Groenewegen+2021` `e<0.10` VLBI (`±19.6 μas`) remain broader than the ZP-v4 chain (`±6.9 μas`), and `Stassun+2016` relies on bolometric EB calibration. All `H_0` numbers are sensitivity figures only.
6. **Adaptive lineage:** `ZP-v4` is the fourth sequential pre-registered iteration (`ZP-v1 -> ZP-v2 -> ZP-v3 -> ZP-v4`).

---

## 4. Audit Questions

1. **Q1 (`QUALIFIED` vs `PROVISIONAL` for `gaia_dr4_bright_red_zp_chain_v4`):** Does `gaia_dr4_bright_red_zp_chain_v4` merit promotion to `QUALIFIED (V4_INDEPENDENT_REPLICATED)` under its standalone pre-registration lock `pre_registration/PHASE8_ZPV4_STANDALONE_LOCK.json`? State `YES` or `NO` explicitly and provide the mandatory verbatim claim-boundary caveat.
2. **Q2 (Independent Filesystem, Hash, Lock-Diff & Offline Replay Verification):** Verify:
   - `git diff 6abffdcbad8936a717c74112241f1f5d78a2632d -- scripts/56_p8_zp_v4_multihemisphere_qualified.py pre_registration/PHASE8_ZPV4_STANDALONE_LOCK.json data/p4_gate_p1c_milliquas_spec_qso_dr4.parquet data/p3_gate1_wb_bright_red_fullsky_dr4.parquet data/step6b_shoes74_remediated_v2.parquet data/p6_stassun16_eb_dr4.parquet data/p4_gate_p1c_vlbi_external_truth_dr4.parquet` (0-byte diff on frozen lock assets)
   - All `16/16` SHA-256 hashes in `MANIFEST_P8.sha256` and git tracking status of all 16 files
   - Deterministic offline replay via `scripts/56_p8_zp_v4_multihemisphere_qualified.py --offline` (comparing every metric and gate against `results/p8_zp_v4_multihemisphere_qualified.json`)
   - Whether any unstated bug, circularity, data leakage, or claim overreach exists.
