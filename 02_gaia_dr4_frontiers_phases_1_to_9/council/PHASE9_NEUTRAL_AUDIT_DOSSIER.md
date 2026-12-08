# Phase-9 Neutral Verification Dossier: Standalone Blind `gaia_dr4_bright_red_zp_chain_v5`

**Purpose:** Independent adversarial audit of standalone blind replication `gaia_dr4_bright_red_zp_chain_v5` under pre-registration lock `pre_registration/PHASE9_ZPV5_STANDALONE_LOCK.json` (git-committed BEFORE execution at `5f5151b407f83c6b58a1e62d265aeb7b46993152`).

**Outcome up front (zero overrides):** Locked gate `Z2` **FAILED** (`8-New-GC − LMC-New = -6.10 ± 2.29 μas, -2.66σ` vs locked `< 2.5σ`), giving `ALL_5_GATES_PASS = False` (`Z1=True, Z2=False, Z3=True, Z4=True, Z5=True`). Under the standalone lock contract, `gaia_dr4_bright_red_zp_chain_v5` is **NOT** eligible for `QUALIFIED` promotion and will be recorded strictly as `PROVISIONAL` (`DEVELOPMENT_REVIEW`). This audit verifies provenance, offline replay, and whether the bounded scientific findings from the passing gates and the `Z2` falsification itself are sound.

---

## 1. Provenance, Pre-Execution Lock & Strict-LF Portability

- **Pre-execution lock commit:** `5f5151b407f83c6b58a1e62d265aeb7b46993152`
- **Frozen lock JSON:** `pre_registration/PHASE9_ZPV5_STANDALONE_LOCK.json` (`SHA-256: 3918db0106855836...`, LF)
- **Frozen execution script:** `scripts/60_p9_zp_v5_blind_replication_qualified.py` (`SHA-256: 0153f58aeb98e33b...`, LF)
- **Frozen upstream & blacklist assets (12 total):** `scripts/60`, `scripts/dr4_lib.py`, 6 upstream raw Parquets, and 4 prior P7/P8 blacklist Parquets (`127,495` unique prior `source_id`s).
- **Complete manifest:** `MANIFEST_P9.sha256` — **21/21 files ALL git-committed with strict LF line endings** (working-tree SHA-256 == Git blob SHA-256 across all 21 files).
- **Self-contained offline replay:** `python scripts/60_p9_zp_v5_blind_replication_qualified.py --offline --out <tmp.json>` reads zero Phase-4/6/7/8 JSON files and reproduces `results/p9_zp_v5_blind_replication_qualified.json` bit-identically (except `meta.run_utc`) in ~0.4 s.

---

## 2. Exact Blind Measurements & Gate Table (`results/p9_zp_v5_blind_replication_qualified.json`)

### 2.1 Blind Disjointness, Raw Pre-Filter Hygiene & Sample Precision (`Z1 = True`)
- **Zero overlap vs 127,495 prior P7+P8 stars:** `8NewGC = 0`, `LMC_New = 0`, `SMC_New = 0`, inter-dataset overlap = `0` (`zero_overlap_all = True`).
- **Pre-filter raw hygiene (checked BEFORE dropping any NaNs):**
  - `8NewGC_dwarfMS`: `raw = 17,316`, `drop_null = 0`, `non95 = 0`, `unrel_bad = 0`
  - `LMC_6NewFields_pureBlueMS`: `raw = 23,263`, `drop_null = 0`, `non95 = 0`, `unrel_bad = 0`
  - `SMC_4NewFields_2Stratum`: `raw = 59,264`, `drop_null = 0`, `non95 = 0`, `unrel_bad = 0`
  - All-Sky Blue WB: `3` unreliable secondaries (`unreliable_astrometry_2 != False`) explicitly excluded before analysis.
- **Bridge Precision (all matched-aperture, zero parallax cut, local kinematic PM cut, extinction-aware CMD):**
  - **Bridge A (8 Brand-New Disjoint Multi-Hemisphere GCs: M92, M71, M12, M10 [North]; M22, M55, NGC3201, NGC6541 [South]):** Strict Harris (2010) `M_{G,0} > +3.8` dwarf MS (`med M_{G,0} = +4.33 to +5.21`, `med (BP-RP)_0 = 0.61–0.82`) + CMD RGB/HB Mid: `N_mid = 711`, `N_faint = 15,491`, **`Δϖ = -3.19 ± 2.00 μas`** (`χ²/dof = 2.38`, `EQ = -4.32 ± 1.83`).
  - **Bridge B (6 Brand-New Rotated Outer-LMC Fields, `r_ring = 4.8°`, NNW/ENE/ESE/SSE/WSW/WNW):** Pure blue upper MS `(BP-RP)_0 ∈ [0.05, 0.55]` (`med (BP-RP)_0 = 0.14–0.28`, `0%` red clump) + CMD RGB Mid: `N_mid = 5,976`, `N_faint = 13,693`, **`Δϖ = +2.91 ± 1.12 μas`** (`χ²/dof = 0.63`, `EQ = +5.18 ± 2.03`, max centroid sep `0.255°`).
  - **Bridge C (4 Brand-New Rotated Outer-SMC Fields, `r_ring = 2.3°`, NE/SE/SW/NW, 2-Stratum CMD):**
    - Stratum 1 (**Pure Blue Upper MS** `(BP-RP)_0 ∈ [0.05, 0.55]`, `0%` metal-poor RC): `N_mid = 2,147`, `N_faint = 913`, **`Δϖ = -0.22 ± 3.26 μas`** (`χ²/dof = 0.87`, max centroid sep `0.061°`).
    - Stratum 2 (**Evolved Metal-Poor RC/RGB Candidate Stratum**, `(BP-RP)_0 ∈ [0.65, 1.05]`, `med M_{G,0} = +0.11`, explicitly NOT main sequence): `N = 45,007`, `Δϖ = +0.45 ± 1.35 μas`.
  - **All-Sky 12/12 HEALPix Balanced Gaia DR4 QSOs (`MOD(source_id, 10) = 0`, zero `TOP` cap, `PM < 3σ`, `flags_qsoc = 0`, `P_qso > 0.99`, `z > 0.1`):** **`N = 56,284`** (`1,936–8,469` per pixel across all 12 pixels), pooled `+0.99 ± 0.57 μas`, **12-pix IVW `+1.03 ± 0.57 μas` (`EQ = +1.14 ± 0.68`, `χ²/dof = 0.99`!)**, `G-slope = -0.27 ± 0.68 μas/mag`.
  - **Gate Z1:** `True`.

### 2.2 Red-Clump-Free Pure-MS Compatibility (`Z2 = False` — Honest Blind Falsification!)
- `WB_clean[0.15, 0.90]` (`-4.96 ± 3.34`) − `8NewGC` (`-3.19 ± 2.00`): `-1.77 ± 3.89 μas` (`-0.45σ`, `se = 3.89 ≤ 4.5`)
- `WB_clean[0.15, 0.90]` − `LMC_New` (`+2.91 ± 1.12`): `-7.87 ± 3.52 μas` (`-2.23σ`, `se = 3.52 ≤ 4.5`)
- `LMC_New` − `SMC_New_PureBlueMS` (`-0.22 ± 3.26`): `+3.13 ± 3.45 μas` (`+0.91σ`)
- **`8NewGC` (`(BP-RP)_0 ≈ 0.72`) − `LMC_New` (`(BP-RP)_0 ≈ 0.16`):** **`-6.10 ± 2.29 μas` (`-2.66σ`, `se = 2.29 ≤ 3.5`) → FAILS LOCKED `< 2.5σ` THRESHOLD!**
- Note replication across two completely disjoint samples: Phase 8 found `7-GC (-1.25 ± 0.90) − LMC (+1.42 ± 0.89) = -2.67 ± 1.27 μas (-2.11σ)`, and Phase 9 blind replication found `-6.10 ± 2.29 μas (-2.66σ)` (combined inverse-variance difference `-3.48 ± 1.11 μas`, `3.1–3.4σ` residual chromatic/population difference between `(BP-RP)_0 ≈ 0.16` hot LMC B/A stars and `(BP-RP)_0 ≈ 0.72–0.78` GC solar G/K dwarfs!).
- **Gate Z2:** `False`.

### 2.3 Fresh Blind Sky Stability, Crowding Null & Mid-Tier Foreground Ablation (`Z3 = True`)
- **North 4-New-GC (`-5.73 ± 2.46`) vs South 4-New-GC (`-2.20 ± 3.07`):** `-3.53 ± 3.93 μas` (`-0.90σ`)
- **8-New-GC crowding null (inner half vs outer half):** `+4.26 ± 3.57 μas` (`+1.19σ`)
- **Mid-tier tight-PM MW foreground ablation (`< 1.5 μas` threshold):**
  - 8-New-GC (`0.6× r_pm`): **`-0.02 μas`**
  - LMC-New (`r_pm < 0.15`): **`-0.13 μas`**
  - SMC-New (`r_pm < 0.15`): **`+0.12 μas`**
- **Gate Z3:** `True`.

### 2.4 Floor-Free Local-Patch Magellanic QSO vs Geometric EB Closure (`Z4 = True`, Opus #6 Resolved!)
- **Local Gaia DR4 QSOs (`r < 12°`):** `LMC_12deg` (`N = 3,502`, `χ²/dof = 1.03`): **`+0.52 ± 1.80 μas`**; `SMC_12deg` (`N = 4,675`, `χ²/dof = 1.06`): **`+2.28 ± 1.62 μas`**.
- **LMC-New Floor-Free Closure (ZERO 5.85 μas floor!):**
  - Predicted Mid offset (`z_QSO_loc + Δϖ_LMC_new`): `+0.52 + 2.91 = +3.43 ± 2.12 μas`
  - Observed Mid RGB − Pietrzyński+2019 (`23.89 − 20.16`): `+3.73 ± 0.61 μas`
  - **Gap (ZERO floor):** **`+0.31 ± 2.21 μas (+0.14σ)`**!
- **SMC-New Floor-Free Closure (ZERO 5.85 μas floor!):**
  - Predicted Mid offset (`z_QSO_loc + Δϖ_SMC_new`): `+2.28 - 0.22 = +2.06 ± 3.64 μas`
  - Observed Mid RGB − Graczyk+2020 (`21.77 − 16.02`): `+5.75 ± 1.61 μas`
  - **Gap (ZERO floor):** **`+3.69 ± 3.98 μas (+0.93σ)`**!
- Absolute checks with `5.85 μas` regional floor: LMC `+0.63σ`, SMC `+0.95σ`, `LMC − SMC` (`+2.12` vs `+4.14`, `-0.24σ`).
- **Gate Z4:** `True`.

### 2.5 Self-Contained ZP-v5 Chains & External Benchmarks (`Z5 = True`, Half-Open `bright_wb_2d = -2.83 ± 1.05 μas`)
| Chain Variant | `G_eff` | `z_QSO(G_eff)` | Bridge `Δϖ` | `zp_off` (meas / tot w/ 5.85) | vs EB 3.5-MAD (`+3.58±9.61`) | vs EB Uncl. (`+5.95±11.76`) | vs VLBI `e<0.10` (`+36.1±19.6`) | SH0ES `H_0` **sensitivity only** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **12/12 DR4-QSO + Blind Pure-MS** | 18.78 | `+0.92 ± 0.61` | `+1.31 ± 1.79` | **`+0.61 ± 2.16 / ±6.24`** | `-0.26σ` | `-0.40σ` | `-1.73σ` | `74.07 ± 1.37` |
| **12/12 DR4-QSO + Clean Blue-WB** | 18.11 | `+1.10 ± 0.63` | `-4.74 ± 3.17` | **`+6.47 ± 3.40 / ±6.76`** | `+0.25σ` | `+0.04σ` | `-1.43σ` | `74.97 ± 1.45` |
| **Milliquas-QSO + Blind Pure-MS** | 18.78 | `-6.16 ± 3.97` | `+1.31 ± 1.79` | **`+7.68 ± 4.48 / ±7.37`** | `+0.34σ` | `+0.12σ` | `-1.36σ` | `75.15 ± 1.52` |
| **Milliquas-QSO + Clean Blue-WB** | 18.11 | `-6.59 ± 3.10` | `-4.74 ± 3.17` | **`+14.16 ± 4.56 / ±7.42`** | `+0.87σ` | `+0.59σ` | `-1.05σ` | `76.16 ± 1.56` |

- **Phase-7 ↔ Phase-8 LMC `[0.2, 0.6)` Reconciliation (Opus #2):** Recomputed directly inside `scripts/60`: `601/625` P7 rows sit inside P8 (`+36.25 ± 5.33` vs full P8 `+21.75 ± 1.12` -> `+2.78σ` 5% `TOP 2500` subsample fluctuation) plus `24` P7 rows excluded by P8 PM/`odd_win` (`+58.90 ± 25.36 μas`).
- **Gate Z5:** `True`. **`ALL_5_GATES_PASS`:** `False` (4/5 pass; `Z2 = False`).

---

## 3. Audit Questions

1. **Q1 (Governance & Scientific Validation of Bounded Findings):**
   - Confirm that `gaia_dr4_bright_red_zp_chain_v5` MUST remain `PROVISIONAL` (`ALL_5_GATES_PASS = False`, `Z2 = False`).
   - Independently assess the scientific soundness and exact claim boundaries of the three main Phase-9 findings: (a) the `56,284`-QSO 12/12 balanced DR4 QSO zero-point (`+1.03 ± 0.57 μas`) vs Northern Milliquas (`-6.59 ± 3.10 μas`), (b) the floor-free local-patch Magellanic QSO vs geometric EB closure (`+0.14σ` LMC, `+0.93σ` SMC) and `< 0.15 μas` Mid-tier foreground stability, and (c) the replicated `3.1–3.4σ` residual bridge split between `(BP-RP)_0 ≈ 0.16` LMC blue MS and `(BP-RP)_0 ≈ 0.72–0.78` GC dwarfs.
   - Provide mandatory verbatim caveats if these `PROVISIONAL` findings are reported in the manuscript.
2. **Q2 (Independent Provenance, 0-Byte Lock Diff, 21/21 LF Blob Hashes & Offline Replay):**
   - Verify `git diff 5f5151b407f83c6b58a1e62d265aeb7b46993152` on all 12 frozen lock assets (`0` bytes), all `21/21` SHA-256 hashes (working tree AND Git blobs!), `0` `source_id` overlap against all `127,495` prior P7+P8 stars, and deterministic offline replay of `scripts/60_p9_zp_v5_blind_replication_qualified.py --offline`.
