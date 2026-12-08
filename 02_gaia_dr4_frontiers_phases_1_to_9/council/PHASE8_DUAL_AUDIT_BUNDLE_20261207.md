# PHASE-8 IMMUTABLE DUAL BLIND AUDIT BUNDLE (`gaia_dr4_bright_red_zp_chain_v4`, 2026-12-07)

- **UTC:** 2026-12-07T22:58:32Z
- **Pre-Execution Standalone Lock Commit:** `6abffdcbad8936a717c74112241f1f5d78a2632d` (parent `aa3137f3a67500a9333f58898364c3483bc74067`)
- **Audited Execution Commit (16/16 manifest files git-tracked):** `5e4c1d0448ab1686fc776c1ec04850c13c848d2d`
- **Independent Verification (OpenAI Codex `gpt-6.1-sol`, high, read-only sandbox):**
  - `0-byte` diff against `6abffdc` on all locked assets; `8/8` frozen lock hashes match; `16/16` manifest hashes & git-tracking verified (`14/16` match LF git blobs directly, `2/16` CRLF JSONs).
  - **802/802 numeric scalars and 15/15 Booleans matched bit-identically on offline replay** (`0.28–0.63 s`, zero prior JSON reads).
- **BINDING GOVERNANCE DECISION (ZERO OVERRIDES):**
  - **UNANIMOUS `NO` (Claude Opus: `NO` + OpenAI Codex: `NO`) → RETAINED STRICTLY AS `PROVISIONAL` (`DEVELOPMENT_REVIEW`)**
  - Substantive scientific blockers surfaced independently by the two referees:
    1. **OpenAI Codex:** `78.41%` (`6,744/8,601`) of SMC `[0.15, 0.90]` faint stars lie at `BP-RP >= 0.65` (`med BP-RP = 0.854, med G = 19.14 -> M_G = +0.16`), representing the blue-shifted metal-poor SMC red clump rather than a pure main-sequence sample (invalidating the "100% red-clump-free MS" claim); plus omitted shared-Mid covariance (`0.01 uas`), pre-audit row filtering defect, centroid offset (`0.04–0.08 deg`), and CRLF manifest portability issue.
    2. **Claude Opus:** Reused Phase-7 LMC field centres (not blind); unreconciled Phase-7↔8 LMC `[0.2, 0.6)` bin shift (`-14.02` vs `+1.23/-1.20`); SQL-filtered `unreliable_astrometry == False` trivial by construction; untested `7.4–9.7 uas` gap between `(QSO + bridge)` and direct LMC/SMC geometric EB Mid parallaxes (untested Mid-tier foreground vs local Magellanic regional ZP patch); `chi2/dof = 2.2–2.7` inter-group dispersion.

---

## PART A — SHA-256 MANIFEST (`MANIFEST_P8.sha256`, 16/16 Git-Tracked)

```text
0e86e68f902bb5e33298c0bceb04a4ad1008ce5e592b8a36d704133243715d77  pre_registration/PHASE8_ZPV4_STANDALONE_LOCK.json
8e854403a73c8187130ff6f0f0bd7270a891999d0315b0b6208f8071a53043d3  scripts/56_p8_zp_v4_multihemisphere_qualified.py
c5849fc28ca1792f42a52b2d5570088930c6be6affd9a1fdc98d4854b3f13b4d  scripts/57_make_phase8_figure_and_manifest.py
2bc02a7a7677b1d0a122dacf4dbe05623fa776a6449af5688732b33900481803  scripts/dr4_lib.py
b27fc114743a5b81c3cb8881b45fd57816f88c07b10ba26d126893aeff71740e  data/p4_gate_p1c_milliquas_spec_qso_dr4.parquet
b47e4c671980e46e1a18e5645a9980ace3898637e85321b2160bcdae751fae1d  data/p3_gate1_wb_bright_red_fullsky_dr4.parquet
fb7d72fc4b3edffae68bb1387e396b7fd22d75ccc55f3e9fe621ad08debcc1e6  data/p7_blue_bridge_dr4_params_audited.parquet
1c1879b0fc3d224edc77af3b3191a1afd9c91ee88540ab374273228fb54c168e  data/step6b_shoes74_remediated_v2.parquet
c474c0cad68e435e2f7c0fabc19e2b7e1bd88f28f918710760c8cf1a950c9846  data/p6_stassun16_eb_dr4.parquet
e8eb2740c69201633820a156eb3f4cf0c27b7123e5ca447601e97564a4a91c38  data/p4_gate_p1c_vlbi_external_truth_dr4.parquet
d29a3986d0b2b59909b10f0e0274cce9cc95f95822868d00ebab74d26835f111  data/p8_7gc_outerhalo_nonwd_dr4.parquet
e4c02ee2221fa04128cd0bf37ba8dd078b16dbe931b89482de0290fe0e9e7aaa  data/p8_lmc_6fields_blue_dr4.parquet
ec1dba5199013c84e50b7a83618183d9405bd4247015ca5f222509c4da811565  data/p8_smc_4fields_blue_dr4.parquet
de5d22a1ec91065099d66231bfc4ce5b4420b6c4f42ef9baf88a7b0e009eb029  data/p8_blue_bridge_dr4_full_cov_audited.parquet
13e34d32145806c9f72b6f791ba2ab0af3996d12381ca8fe821c62b1eb854a71  results/p8_zp_v4_multihemisphere_qualified.json
f7675a62c282cb47816b2c8d3dc4ef5f29e90411d9ea4e3541a3ecb363a36aae  figures/fig_p8_1_zp_v4_multihemisphere_qualified.png
```

---

## PART B — NEUTRAL AUDIT DOSSIER (`council/PHASE8_NEUTRAL_AUDIT_DOSSIER.md`)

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


---

## PART C — VERBATIM STRICTLY BLIND AUDIT: CLAUDE OPUS (Read-Only `Read,Glob,Grep`)

# Referee report: `gaia_dr4_bright_red_zp_chain_v4` (Phase-8)

**What I did:** I only read files, using Read, Glob and Grep. I did not run any shell command. That means I did not run `git diff`, compute any SHA-256 hash, or run the offline replay. Anything below that needs one of those is marked as unverified. The arithmetic in point 6 is my own, done by hand from the numbers in the results JSON and the dossier; no code was run.

---

## Q1 — Promote to `QUALIFIED (V4_INDEPENDENT_REPLICATED)`? **NO.** Keep it PROVISIONAL.

**Mandatory claim-boundary caveat (copied verbatim from `PHASE8_ZPV4_STANDALONE_LOCK.json:30-35`):**
> - "All SH0ES H0 numbers are fixed-ZP sensitivity figures only, never standalone H0 measurements."
> - "Quoted absolute ZP uncertainties remain conditional on the adopted 5.85 uas ESA DR4 spatial covariance floor."
> - "Stassun+2016 comparison remains conditional on detached-EB bolometric calibration (with unclipped and MAD-clipped sensitivity reported side-by-side)."
> - "Adaptive development history (ZP-v1 -> ZP-v2 -> ZP-v3 -> ZP-v4) remains explicitly disclosed."

All five gates are recorded as `True` (`results/p8_zp_v4_multihemisphere_qualified.json:1132-1137`), and the 7-GC and SMC bridges are real progress. Promotion still fails on the issues below. Points 1 and 6 are the ones that block it.

1. **The LMC bridge is not fresh data, so "independent replication" overstates it.** Phase-8 uses the same LMC field centres as Phase-7: for example `(80.89, -66.26)` and `(80.89, -73.26)` at `scripts/56_…py:108-109`, matching `scripts/51_p7_…py:101-102`.
   - Phase-7's colour-binned and absolute results for these fields (`results/p7_lmc_and_blue_bridge_zp_v3.json:108-174`, including Pietrzyński diff `+2.88`) were seen before the ZP-v4 lock was written.
   - The lock's own "phase7_audit_resolutions" says the design was built in response to those results.
   - So the LMC half of Z2, Z3 and Z4 is not a blind test. Only the 7-GC and SMC data are new.

2. **Phase-7's colour-matched failure was never reconciled.** Phase-7 measured the LMC `[0.2,0.6)` bin at **−14.02 ± 5.21 µas** with N=623 (`p7_…json:126`, and the reason given at `scripts/54_…py:213-214`). Phase-8 gives `[0.15,0.40]` = +1.23 ± 1.25 with N=15,430, and `[0.40,0.65]` = −1.20 ± 2.42.
   - The sample is about 25× larger and the answer moved by about 2.5σ, in the same fields.
   - The cause is probably the removal of TOP truncation and the new matched apertures, but the dossier never shows this.
   - Needed: run the Phase-8 estimator on Phase-7's rows, or the reverse, so the change is explained rather than assumed.

3. **One Z1 check passes by construction.** Every fresh query already has `AND unreliable_astrometry = 'false'` in its SQL (`56_…py:273, 304, 335`). So "100% `unreliable_astrometry == False`, 0 violations" cannot fail.
   - `astrometric_params == 95` probably cannot fail either: Phase-7 also found 100% (`54_…py:205`).
   - The lock calls these checks "non-trivial". They are not.
   - Minor: the 3 Blue-WB stars flagged unreliable are kept in the WB statistics, and only star 2 of each pair is checked.

4. **Z4 and Z5 are too weak to test a ±6.9 µas claim.**
   - With the 5.85 µas floor, the LMC/SMC absolute checks pass for any offset below about **14.7 µas**.
   - Z5's bright VLBI check (±51 µas) passes anything below about 128 µas. The Stassun EBs (±9.6 to ±11.8) and the precise VLBI (±19.6) are also wider than the chain's own error.
   - Passing these gates means the data did not reject the chain. It does not confirm it.

5. **Z2 also only shows non-rejection, not equivalence.** The dossier admits this. WB−LMC is −1.84σ, and the white-dwarf δν_eff slope is +2.50σ above what the formal covariance predicts. That second result is a genuine sign of a white-dwarf-specific pseudocolour problem in the primary (All-Sky Blue WB) chain.

6. **The chain disagrees with its own geometric anchors (my hand calculation).** Combining the QSO zero-point with each cloud's bridge predicts a Mid-tier bias of about **−4.9 µas (LMC)** and **−6.0 µas (SMC)**. The geometric eclipsing-binary distances in this same run show **+2.55** and **+3.77 µas**.

   | | Predicted (QSO + bridge) | Observed vs geometric EB | Gap | Tension without the floor |
   |---|---:|---:|---:|---:|
   | LMC | −6.27 + 1.42 = −4.85 | +2.55 | 7.4 µas | ≈ 2.0σ |
   | SMC | −6.27 + 0.32 = −5.95 | +3.77 | 9.7 µas | ≈ 2.4σ |

   - The two rows share the same QSO term, so they are not independent.
   - The +9 µas headline zp_off therefore comes from the QSO anchor, and the 5.85 µas floor is what hides this disagreement.
   - An unstated alternative also fits: there is no parallax cut and membership uses proper motion only. Milky Way foreground stars in the Mid tier (G 14–16.5) would push both the absolute Mid parallaxes and the Mid−Faint bridge upward.
   - The GC Mid tier also has no colour cut, while the Faint tier does.

7. **The data disagree more than the error bars allow, and these are the fourth adaptive iteration.** χ²/dof is 2.2–2.7 across only 3–7 groups, and the errors are simply scaled up to cover it. That is on top of v1→v4 adaptive development.

**What would change my vote to YES:**
- Independent confirmation of Q2's shell checks.
- A truly blind second sky region in place of the reused LMC fields.
- The Phase-7↔8 bin reconciliation from point 2.
- A pre-registered test of the QSO vs LMC/SMC anchor disagreement in point 6.
- A foreground-contamination test for the Mid tiers.

---

## Q2 — Filesystem, hash, lock-diff and replay checks

| Check | Status | How I checked |
|---|---|---|
| Lock's frozen hashes match the manifest | ✅ Verified | All 8 frozen entries (script 56, `dr4_lib.py`, 6 parquets) are character-identical between `PHASE8_ZPV4_STANDALONE_LOCK.json:14-21` and `MANIFEST_P8.sha256`. The manifest has 16 entries. |
| On-disk SHA-256 of all 16 files | ❌ **Not verified** | Needs `sha256sum` / `Get-FileHash` |
| All 16 files tracked by git | ✅ Indirectly | All 16 paths appear in `.git/index`. None are in the session-start untracked list, and that status showed no modified tracked files. `data/*.parquet` is gitignored, so these were force-added. |
| 0-byte diff against `6abffdc` | ❌ **Not verified** | Needs `git diff`. **Your command is also incomplete:** it leaves out `scripts/dr4_lib.py` and `data/p7_blue_bridge_dr4_params_audited.parquet`, both of which are frozen in the lock. |
| Order of events | ✅ Consistent | From `.git/logs/HEAD`: lock commit `aa3137f` at 22:41:22Z, addendum `6abffdc` at 22:41:28Z, results `run_utc` 22:44:37Z, execution commit `5e4c1d0` at 22:47:38Z. This cannot rule out exploratory queries run before the lock. |
| Offline replay reproduces the JSON | ❌ **Not executed** | Read only: `--offline` reads just the 4 Phase-8 parquets (`:1015-1018`) plus 5 upstream parquets. I found no reads of Phase-4/6/7 JSON in script 56. `dr4_lib.py:259` opens an index text file, which I did not trace. |

**Replay caveats:**
- The replay only checks that the analysis is deterministic. It cannot check where the data came from, because the 4 Phase-8 parquets came from live TAP queries and can't be regenerated offline.
- `meta.run_utc` changes on every run, so compare everything except that field.
- Running without `--offline` overwrites the committed parquets (`:293, 324, 355, 380`).
- Running without `--out` overwrites the results JSON (`:1006`).

**Minor bugs:**
- `g_eff_lmc_smc` is a plain average (`:824`), while the bridges are combined with inverse-variance weights.
- The bright-WB cells use `between` with both ends inclusive, while the Cepheid weights use half-open bins (`:841-843`), so stars at exactly 9.5 mag can fall in two WB cells.
- The 3 unreliable WB stars are not excluded.

None of these would change a gate result.


---

## PART D — VERBATIM STRICTLY BLIND AUDIT: OPENAI CODEX (`gpt-6.1-sol`, high, Read-Only Sandbox)

**Q1: NO — retain `PROVISIONAL`.** All five numerical gates pass, and the supplied results are reproducible. My objection concerns the scientific interpretation: the claimed “100% main-sequence, red-clump-free” SMC replication is unsupported by the selection and contradicted by a substantial evolved-population candidate component. Mechanical gate passage does not resolve that problem.

The mandatory claim boundaries, verbatim from the lock, are:

> All SH0ES H0 numbers are fixed-ZP sensitivity figures only, never standalone H0 measurements.
>
> Quoted absolute ZP uncertainties remain conditional on the adopted 5.85 uas ESA DR4 spatial covariance floor.
>
> Stassun+2016 comparison remains conditional on detached-EB bolometric calibration (with unclipped and MAD-clipped sensitivity reported side-by-side).
>
> Adaptive development history (ZP-v1 -> ZP-v2 -> ZP-v3 -> ZP-v4) remains explicitly disclosed.

**Q2: filesystem, provenance and replay verification succeeded, with the read-only execution adaptation described below.**

I audited HEAD `5e4c1d0448ab1686fc776c1ec04850c13c848d2d` without consulting another referee’s conclusions.

| Check | Independently observed result |
|---|---|
| Requested seven-path diff against `6abffdcbad8936a717c74112241f1f5d78a2632d` | **0 bytes** |
| Lock commit’s parent | `aa3137f3a67500a9333f58898364c3483bc74067` |
| Lock commit is ancestor of HEAD | **Yes** |
| Eight assets listed in `frozen_hashes_sha256` | **8/8 hashes match; bytes equal their lock-commit versions** |
| Manifest entries | **16 unique paths; 16/16 working-tree hashes match** |
| Manifest-listed files tracked in Git | **16/16** |
| `MANIFEST_P8.sha256` itself tracked | **Yes** |
| Tracked working-tree/index modifications | **None** |

The manifest checks covered every entry:

| File | SHA-256 prefix | Hash / tracked |
|---|---|---|
| `pre_registration/PHASE8_ZPV4_STANDALONE_LOCK.json` | `0e86e68f902bb5e3` | PASS / YES |
| `scripts/56_p8_zp_v4_multihemisphere_qualified.py` | `8e854403a73c8187` | PASS / YES |
| `scripts/57_make_phase8_figure_and_manifest.py` | `c5849fc28ca1792f` | PASS / YES |
| `scripts/dr4_lib.py` | `2bc02a7a7677b1d0` | PASS / YES |
| `data/p4_gate_p1c_milliquas_spec_qso_dr4.parquet` | `b27fc114743a5b81` | PASS / YES |
| `data/p3_gate1_wb_bright_red_fullsky_dr4.parquet` | `b47e4c671980e46e` | PASS / YES |
| `data/p7_blue_bridge_dr4_params_audited.parquet` | `fb7d72fc4b3edffa` | PASS / YES |
| `data/step6b_shoes74_remediated_v2.parquet` | `1c1879b0fc3d224e` | PASS / YES |
| `data/p6_stassun16_eb_dr4.parquet` | `c474c0cad68e435e` | PASS / YES |
| `data/p4_gate_p1c_vlbi_external_truth_dr4.parquet` | `e8eb2740c6920163` | PASS / YES |
| `data/p8_7gc_outerhalo_nonwd_dr4.parquet` | `d29a3986d0b2b599` | PASS / YES |
| `data/p8_lmc_6fields_blue_dr4.parquet` | `e4c02ee2221fa041` | PASS / YES |
| `data/p8_smc_4fields_blue_dr4.parquet` | `ec1dba5199013c84` | PASS / YES |
| `data/p8_blue_bridge_dr4_full_cov_audited.parquet` | `de5d22a1ec910650` | PASS / YES |
| `results/p8_zp_v4_multihemisphere_qualified.json` | `13e34d32145806c9` | PASS / YES |
| `figures/fig_p8_1_zp_v4_multihemisphere_qualified.png` | `f7675a62c282cb47` | PASS / YES |

I compared complete 64-character hashes; the table abbreviates them.

**One provenance qualification:** the manifest hashes Windows working-tree bytes. Git stores LF versions of the lock JSON and results JSON, whereas their working-tree versions use CRLF. Consequently, **14/16 manifest hashes match Git blob bytes directly**; the other two match after restoring CRLF. The manifest itself also differs from its Git blob solely by line endings. This is not a content alteration, but an LF checkout will fail those two checks. Portable archival verification needs an explicit line-ending policy.

Git ancestry and recorded timestamps support the stated lock sequence. They do not independently attest that no earlier, unrecorded execution occurred.

**Offline replay.** I executed the unmodified script’s `__main__` through `runpy`, with arguments:

```text
scripts/56_p8_zp_v4_multihemisphere_qualified.py --offline --out <temporary-path>
```

Because this sandbox prohibits filesystem writes, the final output-file open was intercepted into an in-memory text stream. Existing-directory checks were allowed; actual writes and network connections were blocked. **No physical temporary JSON was created**, so this verifies the complete computation and serialization, with adapted output handling.

Two initial complete executions took approximately **0.63 s and 0.28 s**. Each output contained **847 scalar leaves**:

- **802/802 numeric values matched exactly**, without tolerance.
- **15/15 Boolean values matched exactly.**
- The sole difference was `/meta/run_utc`.
- A subsequent execution confirmed full JSON structural equality after replacing that timestamp.

Runtime tracing showed nine analytical Parquet reads and **no Phase-4/6/7 result-JSON reads**. The expected Phase-8 JSON was read separately by my comparison harness.

I also independently evaluated the lock predicates from the reproduced quantities:

| Predicate | Result |
|---|---|
| Z1 | `True` |
| Z2 | `True` |
| Z3 | `True` |
| Z4 | `True` |
| Z5 | `True` |
| `ALL_5_GATES_PASS` | `True` |

**Adversarial review findings**

1. **Material population-classification overreach.**  
   The faint-cloud queries impose magnitude and colour boxes, without an evolutionary-stage classifier or extinction-aware CMD selection. The Mid queries have no colour restriction at all ([script, line 308](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/56_p8_zp_v4_multihemisphere_qualified.py:308)).

   Independently reconstructing PM selection and per-field clipping reproduced the reported **8,601 SMC faint stars**. Of these, **6,744—78.41%—have `BP−RP ≥ 0.65`**. That subset has:

   ```text
   median BP−RP = 0.85418
   median G     = 19.13809
   locked EB distance modulus = 18.97669
   inferred median M_G before extinction correction = +0.16140
   ```

   This is strong evidence for an evolved-population component rather than a demonstrated pure dwarf sample. Gaia’s observational HR-diagram study explicitly documents metallicity-dependent blueward movement of core-helium-burning populations; a universal colour ceiling cannot establish their absence. This is a population-level inference, not an individual classification of all 6,744 stars. [Gaia Collaboration, observational HR diagrams, §4.3](https://arxiv.org/pdf/1804.09378)

   The asserted universal red-clump exclusion is also undermined by published LMC red-clump selections extending down to **dereddened `BP−RP=0.85`**. Those are different fields and dereddened colours, so this does not establish a contamination fraction here; it does invalidate treating `0.90` as a universal physical boundary. [Magellanic Edges Survey II, §4](https://academic.oup.com/mnras/article/510/1/445/6440186)

   **This is the principal reason for my NO.** The current gates verify the adopted colour boxes and statistical compatibility, but never test the claimed population purity.

2. **Colour-reweighted uncertainties omit shared-reference covariance.**  
   Each fine colour bin reuses the same field’s Mid estimate. The reweighting then combines bin errors as independent ([line 703](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/56_p8_zp_v4_multihemisphere_qualified.py:703)). Adding the calculable shared-Mid covariance alone changes:

   | Reweighted bridge | Reported SE | Including shared-Mid term |
   |---|---:|---:|
   | LMC | 1.00696 | 1.01733 μas |
   | SMC | 1.91080 | 1.92166 μas |

   This is a real, small uncertainty-propagation omission. These supplementary comparisons do not control the locked gates.

3. **Z1 audits filtered rows, rather than every retrieved row.**  
   `prep_and_audit` removes rows missing parallax, bias or colour before counting schema/reliability violations ([line 448](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/56_p8_zp_v4_multihemisphere_qualified.py:448)). An in-memory adversarial fixture with missing parallax and `astrometric_params=31` was silently excluded, while Z1 and all five gates remained true.

   **The supplied three datasets contain zero rows removed by that initial filter**, so this robustness defect does not falsify their reported schema counts.

4. **“Exact covariance closure” is too strong.**  
   The slope diagnostic uses an approximate covariance contribution. It omits the weighted-intercept centering correction, does not propagate uncertainty in the predicted null, and does not model the effects of clipping and selection ([line 192](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/56_p8_zp_v4_multihemisphere_qualified.py:192)). It is useful supporting evidence, but does not establish a “100% first-principles explanation.” The WB excess also remains approximately 2.50σ. This diagnostic is not itself a locked gate.

5. **Matching apertures does not guarantee exact spatial-covariance cancellation.**  
   Mid and faint stars have different spatial distributions and inverse-variance weights. I measured weighted-centroid separations of approximately **0.044–0.083° in the LMC fields** and **0.047–0.073° in the SMC fields**. A field-constant systematic cancels; a varying systematic need not. No spatial covariance kernel is propagated through those different weights. Thus the precision remains conditional on additional spatial assumptions.

6. **Compatibility and provenance have bounded meanings.**  
   The reproduced WB-minus-All-MS difference has a nominal Gaussian 95% interval of approximately **[−11.85, +1.70] μas**. Z2 therefore supplies compatibility under its threshold, without establishing tight equivalence. Z4 also depends materially on its locked floor: removing that floor, while retaining EB-anchor uncertainty, gives approximately **5.20σ for LMC and 13.19σ for SMC**.

   The queries contain no `TOP` clause, but use `MAXREC=50000`; absence of `TOP` alone does not prove complete remote retrieval. Hashes authenticate the supplied tables, not their remote completeness.

I found **no prior-result JSON leakage, no geometric EB parallax entering the fresh membership cuts, and no source-ID overlap among the three fresh datasets**. WB derived differences/errors and QSO corrected parallaxes also recomputed exactly from their available underlying columns. These are substantive successes, but they do not establish the disputed population interpretation.

Promotion should await an extinction-aware population audit and corrected claims, with any changed selection evaluated under a new lock. No repository files or persistent project diary were written because this audit environment is read-only.
