# PHASE-6 IMMUTABLE DUAL BLIND AUDIT BUNDLE (2026-12-07)

- **UTC:** 2026-12-07T21:24:12Z
- **Pre-Registration Lock Commit:** `6d0e67079f2d841165ac28bd9fb7be7aecea9618` (0-byte post-lock diff on all 4 locked scripts)
- **Independent Offline Verification (OpenAI Codex `gpt-6.1-sol`, `reasoning=high`, read-only sandbox):**
  - `0-byte diff` against `6d0e670` on all 4 frozen scripts (`dr4_lib.py`, `p3_epoch_engine.py`, `45`, `46`)
  - `17/17` SHA-256 manifest hashes matched (`pre_registration/MANIFEST_P6.sha256`)
  - `2,259` unique blacklisted IDs reconstructed with `ZERO` overlap in 7th-holdout catalog, trials, calibration, or consumed transits
  - **Bit-exact offline replay of `1,242/1,242` trials** (including seeded nulls & injections, `0` numerical mismatches), **`1,674/1,674` split-half `z` values**, and **`558/558` `chi2` values** from `data/p6_v3_7th_consumed_transits.parquet`!
- **BINDING GOVERNANCE OUTCOMES (HONORED 100% — ZERO OVERRIDE):**
  1. **`gaia_dr4_aenfree_eccentric_epoch_search_v3` → TECHNICAL 5/5 PASS ON 7TH HOLDOUT, KEPT `PROVISIONAL` IN DDRA LEDGER:**
     - Claude Opus ruled **`YES` (`QUALIFIED` within exact locked envelope + mandatory caveat)**.
     - OpenAI Codex confirmed **`v3` technically passed all 5 method-specific gates** (`ALL_5_CLAUSES_PASS=True`) and that a per-method interpretation would support technical approval, **BUT ruled `NO` to ledger promotion under the literal joint wording** of line 4 of `PHASE6_PREREGISTRATION_LOCK.json` (*"BOTH locked pass booleans == True"*, where Milestone 2 was `False`).
     - Honoring strict governance with ZERO silent reinterpretation, `v3` is NOT promoted to `QUALIFIED` in this writeback; its verified 5/5 technical pass & complete verbatim caveats (11/17 LPV/Mira dominance, `[11.0,12.5)` diagnostic 3/126, 288 Mid / 12 Clean null-host imbalance, V3 `q99=+18.23`, V5 `P_ex=87.0%`) are recorded under `DEVELOPMENT_REVIEW` (`PROVISIONAL`).
  2. **`gaia_dr4_bright_red_zp_chain_v2` → REGISTERED STRICTLY AS `PROVISIONAL` (UNANIMOUS CLAUDE + CODEX):**
     - `ALL_4_GATES_PASS=False` (`Z1` failed `N_blue_ms=69 < 80`), 92.6% WD dominance (`Blue_MS` overlap `N=42, ±29.4 uas`), ineffective DR4 `pseudocolour` 5p/6p flag (`2,378/2,378` flagged 6p).
     - Direct zero-colour-extrapolation blue bridge (`+13.06 ± 8.28 uas`) and clipped 45-EB `Stassun+2016` check (`+3.58 ± 9.61 uas`, `0.75 sigma`) provide evidence favoring Chain B over red-branch extrapolation (`-2.31 sigma`), conditional on WD-to-MS ZP equivalence and EB calibration.

---

## PART A — CLEAN SHA-256 MANIFEST (`pre_registration/MANIFEST_P6.sha256`, 17 Files)

```text
61b072bff6d8070dae8c85c94948df7bb94d70c9a49c158632144ada31da99e7  data/p6_blue_bridge_dr4.parquet
c474c0cad68e435e2f7c0fabc19e2b7e1bd88f28f918710760c8cf1a950c9846  data/p6_stassun16_eb_dr4.parquet
d5ec468c2c6705edf09c264c9c5823ab6d16ada3b0a83362714641944e71fef4  data/p6_v3_7th_all_trials.parquet
b19ec14f833b362ee0a9f0e934a05a2ebedae56a79038b5d6cb2bd8e0cfdbbed  data/p6_v3_7th_consumed_transits.parquet
d2a4986b72dc741645886f171d4246db7a1cd78127a33a943b34f79f436b751b  data/p6_v3_7th_inflated_calib_per_star.parquet
7578d7abb1f794460532696acb68e341f7bf1d11010014a3efe0d0711a9a82e0  data/p6_v3_7th_star_catalog.parquet
dc86285ab18e4632e0fa5dc282dcca296a8d5f4348baca8382caa9fa00b75d5f  data/p6_v3_all_triggers_external_vetting.parquet
d500ef68478a769f0ec70392f1bcff99d0949b9346f0b95b0dab3211690a7b32  figures/fig_p6_1_v3_7th_holdout_and_followup.png
91f964bceaa8b10aeb90303acb6a29f5f09ceb1f70cf3ade2b2b2593f88abd0b  figures/fig_p6_2_blue_bridge_zp_resolution.png
68f1a22f48530088cc2693b2c836602c450feab6df5a77012c6dda6747375e63  pre_registration/PHASE6_PREREGISTRATION_LOCK.json
93c79968eaaaa45b0afa1302ef4878785242893765c416c310c4c1d1a7b08b0b  results/p6_blue_faint_bridge_zp_v2.json
1ecb46ec3fb4e0becb58a18af166b8f1e26cb6a00b4b8e8196629fa6f4af5761  results/p6_v3_7th_holdout_qualified.json
39e23f1e1c68862cfd44015fbe002528881b1ed6b96f3b48de7117854a269fef  scripts/45_p6_v3_7th_holdout_qualified.py
1551339268fe0dec2abe277e8d39fee27b5e01413571e54da120da3fb60fbb66  scripts/46_p6_blue_faint_bridge_zp_v2.py
ae7e082083645b035b8f288d2a606e20f343952b88f5e94636fa80772be33f15  scripts/47_make_phase6_figures_and_manifest.py
2bc02a7a7677b1d0a122dacf4dbe05623fa776a6449af5688732b33900481803  scripts/dr4_lib.py
42f12af788ed56a78df231500619519f8f5d0369846c2fbff5b80d7429b7e7e2  scripts/p3_epoch_engine.py
```

---

## PART B — NEUTRAL AUDIT DOSSIER (`council/PHASE6_NEUTRAL_AUDIT_DOSSIER.md`)

# PHASE-6 NEUTRAL INDEPENDENT AUDIT DOSSIER (2026-12-07)

**Audit Protocol:** Strictly blind, independent technical review of two pre-registered Phase-6 deliverables executed under commit `6d0e67079f2d841165ac28bd9fb7be7aecea9618` (zero post-lock diff on all locked scripts). Evaluators with read-only filesystem access should verify git diffs, SHA-256 hashes in `pre_registration/MANIFEST_P6.sha256` (17 files), zero blacklist overlap, and offline replay from `data/p6_v3_7th_consumed_transits.parquet`. Evaluators without shell tools should assess completeness, statistical validity, methodological caveats, and governance compliance from the exact records below.

---

## PART 1 — MILESTONE 1: `gaia_dr4_aenfree_eccentric_epoch_search_v3` (7th Disjoint Confirmatory Holdout — Option B)

### 1.1 Complete Prior Lineage (Disclosed Verbatim)
- **v1 (`scripts/30`, no IPD cut, `thr=10.0`):** FAILED V2 (`9/295 = 3.05%`, `u95=5.70%`); 9/9 triggered stars had `ipd_ha >= 0.175`.
- **v2 (`scripts/30b`, `gaia_source` IPD, `thr=10.0`):** PASSED pooled V2 (`2/302 = 0.66%`; `1/302` in-scope), kept `PROVISIONAL` (`0/22` NSS orbits had non-NULL `gaia_source` IPD).
- **v2.1 (`scripts/38`, commit `97b8589`, unified non-NULL `gaiadr4.all_source_astrometry` IPD, `G ∈ [5, 16]`, `thr=10.0`):** Passed V1, V4 (`280/282 = 99.3%`), V5 (`54/54 = 100%`), FAILED V2 (`10/372 = 2.69%`, driven by `5/72 = 6.94%` in gated bright `G < 8.5`) and V3 (`8/300 = 2.67%`, `q99 = +12.52`).
- **v3 5th Holdout (`scripts/39`, commit `5a4696d`, `G ∈ [8.5, 16.0]`, `k_sys=1.33`, `thr=16.0`, unified ASA IPD):** PASSED 5/5 locked clauses (`V2 1/418 = 0.24%`; `Mid 1/202`, `Clean 0/216`; `V3 4/300`; `V4 163/167`; `V5 41/41`; `1,084/1,084` trials & `1,254/1,254` split-half `z` replayed bit-exact offline by Codex). Codex ruled YES; Claude requested a replication holdout closing `G 11.00–11.64`.
- **v3 6th Holdout (`scripts/42`, commit `97664b1`, untouched settings, 3-way sub-band V2 split `N ≈ 130/band`):** Replicated V1, pooled V2 (`8/403 = 1.99%`, `u95=3.87%`), V3 (`2/300 = 0.67%`, `q99=+14.10`), V4 (`174/180`), V5 (`51/51`), **FAILED** its locked 3-way per-sub-band V2 `u95 <= 5.0%` criterion (`3/133` `u95=6.42%`, `3/126` `u95=6.77%`, in-scope `2/126` `u95=5.60%`; 5th vs 6th Fisher `p = 0.0188`). Both auditors unanimously refused to override `ALL_5_CLAUSES_PASS=False`; `v3` was recorded strictly `PROVISIONAL` (`seq 111–112`).

### 1.2 Phase-6 Locked 7th Disjoint Confirmatory Holdout Design (Commit `6d0e670`)
- **Zero parameter changes from `v3` (`5a4696d`):** `k_sys = 1.33`, `thr_dbic_ecc = 16.0`, `P_scope = [10.0, 400.0] d`, `8.5 <= G <= 16.0`, unified non-NULL `gaiadr4.all_source_astrometry` `ipd_gof_harmonic_amplitude < 0.15` & `ipd_frac_multi_peak <= 2`, blind non-NSS `astrometry_origin == 'all_source_astrometry'`, finite parallax, `ruwe_asa < 1.20`, `n_tr >= 30`; exact frozen `scripts/p3_epoch_engine.py` (`SHA256 42f12af788ed56a78df231500619519f8f5d0369846c2fbff5b80d7429b7e7e2`).
- **Post-lock git diff (`git diff 6d0e670 -- scripts/45_... scripts/p3_epoch_engine.py scripts/dr4_lib.py`):** `0` bytes.
- **Disjointness & Provenance:** Blacklist of all `2,259` unique prior `source_id`s across Phase-3 + v1 + v2 + v2.1 + v3 (5th) + v3-rep (6th) (`0` overlap asserted and verified). Uses `36` brand-new Golden Sample shards (`pool[11:14]`, `3/pixel × 12/12 base pixels`), archiving `57,750` collapsed transits in `data/p6_v3_7th_consumed_transits.parquet`.
- **Locked V2 Partition (Option B Power Sizing):** Locked to the 2 original `v3` strata (`mid_8p5_11` `[8.5, 11.0)` AND `clean_11_16` `[11.0, 16.0]`), requiring `N >= 240` per locked stratum, with `clean_11_16` explicitly balanced across `[11.0, 12.5)` (`12/pix`) + `[12.5, 16.0]` (`12/pix`) to ensure continuous magnitude coverage.

### 1.3 Exact 7th-Holdout Numerical Results (`results/p6_v3_7th_holdout_qualified.json`)

| Clause | Locked Pre-Registered Criterion | Observed 7th-Holdout Result | Pass |
|---|---|---|---|
| **V1 Calib** | `std(z)` (`OE, TB, SD`) at `k_sys=1.33` in `[0.60, 1.25]` for BOTH `mid_8p5_11` and `clean_11_16` | `Mid` (`N=288`, 12/12 pix, `G 8.53–11.00`): `OE=0.855, TB=0.803, SD=0.865`; `Clean` (`N=270`, 12/12 pix, `G 11.03–16.00`): `OE=0.744, TB=0.731, SD=0.814` (diag sub-bands `[11,12.5)` `0.743–0.790`; `[12.5,16]` `0.702–0.832`) | **TRUE** |
| **V2 Blind Trigger Rate** | Each locked stratum `N>=240`; pooled all-P & in-scope `<=2.5%` & `u95<=5.0%`; BOTH locked strata all-P & in-scope `u95<=5.0%` | **Pooled (`N=558`, 12/12 pix, `max_gap=0.2285 mag`):** All-P `8/558 = 1.43%` (`[0.73%, 2.80%]`), In-Scope `6/558 = 1.08%` (`[0.49%, 2.33%]`). **`mid_8p5_11` (`N=288`, 12/12):** All-P `5/288 = 1.74%` (`u95=4.00%`), In-Scope `4/288 = 1.39%` (`u95=3.52%`). **`clean_11_16` (`N=270`, 12/12):** All-P `3/270 = 1.11%` (`u95=3.22%`), In-Scope `2/270 = 0.74%` (`u95=2.66%`). *(Non-locked diag sub-bands inside Clean: `[11,12.5)` `3/126` `u95=6.77%`, in-scope `2/126` `u95=5.60%`; `[12.5,16]` `0/144` `u95=2.60%`.)* | **TRUE** |
| **V3 Matched Nulls** | `300` `1.33×` matched nulls across `300` distinct hosts: `FPR <= 2.5%` & `u95 <= 5.0%` | **`6/300 = 2.00%`** (`95% CI [0.92%, 4.29%]`). *(Note: sample `q99(dbic_ecc) = +18.23 > 16.0`; locked criterion is `FPR <= 2.5%` and `u95 <= 5.0%`.)* | **TRUE** |
| **V4 Empirical Injections** | `300` distinct hosts (`150 Mid + 150 Clean`): pooled `SNR>=2.5` power `>=85%` & `P_ex<5% >=90%`; per stratum `>=80%` & `>=88%` | **Pooled (`300` hosts):** `174/178 = 97.8%` (`[94.4%, 99.1%]`), `P_ex = 92.0%`. **`Mid`:** `86/88 = 97.7%`, `P_ex = 90.7%`. **`Clean`:** `88/90 = 97.8%`, `P_ex = 93.2%`. | **TRUE** |
| **V5 Known NSS Orbits** | In-envelope (`G 8.5–16`, `P 10–400 d`, ASA IPD-clean): `N>=15`, recall `>=90%`, `P_ex<5% >=85%` | **`69/69 = 100.0%`** (`[94.7%, 100%]`), `P_ex = 87.0%` *(lower than 5th `95.1%` & 6th `96.1%`, still `>= 85%`)*; sub-RUWE (`<1.20`): **`10/10` (`8/10` `<5%` P)**. | **TRUE** |
| **Locked Overall** | `ALL_5_CLAUSES_PASS` | **`True`** | **TRUE** |

- **Descriptive 3-Holdout Combined Summary (5th + 6th + 7th, non-confirmatory):** `1,379` unique blind non-NSS stars (`max adjacent G gap = 0.084960 mag` between `12.592692` and `12.677652`), `17/1,379 = 1.23%` all-period triggers (`[0.77%, 1.97%]`), `14/1,379 = 1.02%` in-scope; `12/900 = 1.33%` matched nulls (`[0.76%, 2.31%]`); `161/161 = 100.0%` in-envelope IPD-clean known NSS orbits (`16/16` sub-RUWE `< 1.20`).
- **Between-Holdout Homogeneity (`5th 1/418` vs `6th 8/403` vs `7th 8/558`):** `3×2 χ² = 5.447`, `p = 0.0656` (`5th vs 7th` Fisher `p = 0.0865`; `6th vs 7th` Fisher `p = 0.6116`). 7th holdout Galactic latitude diagnostic: `|b| < 15°` `6/273 = 2.20%` vs `|b| >= 15°` `2/285 = 0.70%` (Fisher `p = 0.1682`).

### 1.4 Pre-Registered External Follow-Up Vetting (`Clause V6-Diagnostic`, ALL 17 Triggers Across 5th + 6th + 7th)
*Strictly diagnostic; zero triggered stars were excluded from V2.*
Note on RVS interpretation: on pulsating Long-Period Variables (LPVs/Miras/AGB stars), elevated `rv_renormalised_gof` reflects atmospheric pulsation rather than necessarily a binary companion. Separating LPVs from non-LPVs cleanly yields:
1. **11 / 17 (`64.7%` of triggers; `0.80%` of `1,379` stars) — Confirmed LPV / Mira / AGB stars (`phot_variable_best_class == 'LPV'` and/or SIMBAD `Mi*`/`LP*`/`LP?`/`AB*`):**
   - `5941365600765264128` (`5th`, `LPV`, `LP?`, `P=360 d`, `ΔBIC=132.6`)
   - `1812616008691319680` (`6th`, `V* DL Del`, known Mira `Mi*`, `LPV`, `rv_gof=8.37`, `P=360 d`, `ΔBIC=44.2`)
   - `6358551854545541120` (`6th`, `V* V Oct`, known Mira `Mi*`, `LPV`, `rv_err=25.65`, `rv_gof=112.5`, `ΔBIC=86.9`)
   - `414249153328907904` (`6th`, `IRAS 01117+5926`, `LP*`, `LPV`, `P=360 d`, `ΔBIC=266.2`)
   - `4069456091064777344` (`6th`, `2MASS J17594341-2250443`, `LP?`, `LPV`, `P=7.0 d`, `ΔBIC=55.8`)
   - `5343473335278106752` (`6th`, `IRAS 11277-5449`, `LP*`, `LPV`, `rv_err=39.25`, `rv_gof=248.0`, `ΔBIC=94.5`)
   - `4041249803998536320` (`6th`, `LPV`, `rv_gof=8.41`, `ΔBIC=30.0`)
   - `1864449842991461376` (`7th`, `IRC +30441`, known AGB `AB*`, `LPV`, `P=9.94 d`, `ΔBIC=134.0`)
   - `6674066749180318208` (`7th`, `HD 191188`, `LPV`, `rv_gof=38.86`, `P=257.1 d`, `ΔBIC=48.1`)
   - `260937478193754880` (`7th`, `IRAS 04467+5213`, `LP*`, `LPV`, `P=6.19 d`, `ΔBIC=36.0`)
   - `1864425718146285184` (`7th`, `IRAS 20334+3435`, `LP*`, `LPV`, `P=360 d`, `ΔBIC=133.4`)
2. **3 / 17 (`17.6%` of triggers; `0.22%` of `1,379` stars) — Non-LPV RVS / SIMBAD Spectroscopic Binaries (not in DR4 NSS):**
   - `2375361182363766912` (`7th`, **`BD-13 103`**, SIMBAD `SB*`, `NON_VARIABLE`, `ruwe_asa=1.154`, `rv_gof=27.14`, `P=134.3 d`, `e=0.25`, `ΔBIC=88.8`)
   - `4041269560903660800` (`6th`, `HD 320320`, `POSSIBLE` var, `rv_err=4.72 km/s` over 17 RVS transits, `P=43.9 d`, `ΔBIC=81.6`)
   - `251915813490427392` (`6th`, `SOLARLIKE` var, `rv_err=4.25 km/s` over 43 RVS transits, `P=321.4 d`, `ΔBIC=63.4`)
3. **1 / 17 (`5.9%`; `0.07%` of `1,379`) — Half-Year Scan-Law Alias:** `1864437232967357824` (`7th`, `TYC 2694-66-1`, `NON_VARIABLE`, `rv_gof=-2.37`, `P=180.0 d`, `ΔBIC=185.3`).
4. **2 / 17 (`11.8%`; `0.15%` of `1,379`) — Unexplained Candidates:** `1864452278223442816` (`7th`, `HD 196344B`, `ΔBIC=18.7`, `9` optical DR4 neighbors `<5"`, nearest `1.35"`, `ΔG=5.02`) and `2951970948559875840` (`7th`, `TYC 5373-1773-1`, `NON_VARIABLE`, `rv_gof=-1.98`, `0` neighbors, `P=46.88 d`, `ΔBIC=107.2`).

*(Note: Notice that `clean_11_12p5` in the 7th holdout had `3/126` triggers (`260937478193754880` LPV, `1864425718146285184` LPV, `2951970948559875840` unexplained), matching the 6th holdout's `3/126` LPVs in `[11.0, 12.5)` — demonstrating why bright-to-intermediate AGB/LPV stars occur preferentially at `G ~ 8.5–12.5`.)*

---

## PART 2 — MILESTONE 2: `gaia_dr4_bright_red_zp_chain_v2` (Zero-Extrapolation Blue Faint Bridge + External EBs)

### 2.1 Motivation & Pre-Registered Design (`scripts/46`, Commit `6d0e670`, 0-byte post-lock diff)
Phase-4 (`gaia_dr4_bright_red_zp_chain_v1`, kept `PROVISIONAL`) exhibited a `30.7 μas` gap between linearly extrapolating a red M-dwarf faint bridge (`BP-RP_2 ~ 2.5`) to Milliquas QSO colour (`BP-RP = 0.65`) — yielding Chain A (`+41.12 ± 12.14 μas`, `H_0 = 80.52 ± 2.31`) — versus using the direct red bridge mean — yielding Chain B (`+10.44 ± 8.80 μas`, `H_0 = 75.58 ± 1.71`). Phase-6 queried all 6 RA slices of El-Badry+2021 (`J/MNRAS/506/2269/catalog`) for `BinType=WDMS` (`4,250` raw) and `BinType=MSMS` blue faint secondaries (`935` raw), cross-matched to `gaiadr4.gaia_source` + unified `all_source_astrometry` (`ruwe_asa < 1.25`, `ipd_ha_asa < 0.15`, `ipd_mp_asa <= 2`, `theta >= 3"`, `sepAU < 20,000`, `|Δπ| < 5σ`), yielding **`N = 2,378` clean all-sky (`12/12` base pixels) blue wide-binary pairs**.

### 2.2 Exact Numerical Results (`results/p6_blue_faint_bridge_zp_v2.json`) & Disclosed Failures/Caveats
- **Sample Composition & Two Explicitly Disclosed Caveats/Bugs:**
  1. **White-dwarf dominance (`Z1 = False`):** `WD_secondary = 2,203` (`92.6%`), `Other_blue_or_ambig = 105`, **`Blue_MS_secondary = 70` raw (`69` after MAD clip < locked `N_blue_ms >= 80` gate -> `Z1 = False` and `ALL_4_GATES_PASS = False`!)**. In the overlapping colour range `[0.3, 1.4]`, `WD` (`N=984`) gives `+0.11 ± 3.75 μas` vs `Blue_MS` (`N=42`) `+28.30 ± 29.35 μas` (`diff = -28.19 ± 29.59 = -0.95σ`). Because the Blue-MS-only SE is `±29.4 μas`, this test has low statistical power against a `~10–25 μas` WD-specific Balmer/SED parallax offset.
  2. **Gaia DR4 `pseudocolour` 5p/6p flag bug:** `scripts/46` defined `astrom_6p_2 = pseudocolour_2.notna()`, which flagged `2,378/2,378` stars as `6p` (`5p = 0`) because Gaia DR4 populates BOTH `nu_eff_used_in_astrometry` and `pseudocolour` on all 2,378 stars. Thus the intended 5p-vs-6p split was not actually performed.
- **Direct Zero-Extrapolation Measurements (Zero Colour Extrapolation at `BP-RP_QSO = 0.655`, `G2_node = 19.15`):**
  - Milliquas `Type=='Q*'` spectroscopic QSO anchor evaluated at `G = 19.15`: **`z_QSO = -5.46 ± 4.82 μas`**.
  - Direct QSO-colour window `BP-RP_2 ∈ [0.15, 1.15]` (`N = 1,243`, `12/12` pix): **`dplx_blue = -4.77 ± 3.17 μas`** (`χ²/dof = 1.00`).
  - Blue WLS 2D at `(BP-RP_2 = 0.655, G_2 = 19.15)` (`N = 2,232`): **`-1.39 ± 4.03 μas`** (`col_slope = +0.80 ± 5.43 μas/mag`, flat).
  - Blue WLS 3D adding `G_1 = 15.94` (exact bright-WB `G_2` median): **`-3.63 ± 4.83 μas`** (`G_1` slope `-1.40 ± 1.67`, shift `2.23 μas < 6.0`).
  - Sky stability (`|b| < 20°` vs `>= 20°`): `-6.43 ± 3.71` vs `-2.35 ± 2.54` (`diff = -4.08 ± 4.50`, `-0.91σ`).
- **Full 8-Bin Combined Chromatic Profile (`N = 4,294` deduplicated blue + Phase-3/4 red pairs across `BP-RP_2 ∈ [-0.5, +4.0]`):**
  - `[-0.5, +0.2)`: `-4.28 ± 2.74` (`N=977`) | `[+0.2, +0.6)`: `-5.46 ± 4.26` (`N=701`) | `[+0.6, +1.0)`: `+2.43 ± 6.35` (`N=342`) | `[+1.0, +1.5)`: `+0.03 ± 9.38` (`N=227`)
  - **`[+1.5, +2.0)`: `-20.07 ± 5.77` (`N=195`, `χ²/dof=0.89`)** | `[+2.0, +2.5)`: `-0.64 ± 3.64` (`N=727`) | `[+2.5, +3.0)`: `+5.33 ± 3.86` (`N=811`) | `[+3.0, +4.0)`: `+12.29 ± 7.60` (`N=246`).
  - Model comparison (`N=4,227`): Global linear slope drops to `+2.03 ± 1.32 μas/mag` (`Δχ²_lin_vs_flat = 2.35`); a broken hinge at `BP-RP_2 = 1.5` improves over global linear by **`Δχ² = 4.80` (`p = 0.0284`)** (`blue_slope = -4.90 ± 3.42`, `delta_red_slope = +15.72 ± 7.17 μas/mag`).
- **Bright-Star ZP Chain & External SH0ES `H_0` Sensitivity (anchored to Milliquas + 2D bright-WB `-2.83 ± 1.05 μas` + `5.85 μas` spatial floor):**
  - **Primary (Direct QSO-Window Blue Bridge):** `zp_off = +13.06 ± 5.86 (meas) ± 5.85 (spat) = ± 8.28 μas` | External SH0ES `H_0 = 75.99 ± 1.66 km/s/Mpc`. Tension vs Phase-4 Chain A (`+41.12`): **`-2.31σ`**; vs Chain B (`+10.44`): **`+0.30σ`**.
  - **WLS 3D at exact `(G_1=15.94, G_2=19.15, BP-RP_2=0.655)`:** `zp_off = +11.91 ± 6.91 (meas) ± 5.85 (spat) = ± 9.05 μas` | `H_0 = 75.81 ± 1.75`.
  - **WD-Only Overlap `[0.3, 1.4]`:** `zp_off = +8.18 ± 8.52 μas` (`H_0 = 75.23 ± 1.66`).
  - **Blue-MS-Only Overlap `[0.3, 1.4]` (`N=42`):** `zp_off = -20.01 ± 30.33 μas` (`H_0 = 71.05 ± 4.60`).
- **Independent Non-Gaia Bright-Star External Truth Cross-Checks:**
  - **Stassun & Torres (2016) Detached EBs (`J/ApJ/831/L6`):** `116/116` matched (`15"` cone + `|G-V|<1.8`); `N = 54` clean ASA (`RUWE<1.25`, IPD-clean, `med G = 9.04`), `N = 45` after 3.5-MAD clip: **`DR4_corr − plx_EB = -3.58 ± 9.61 μas` (`χ²/dof = 0.79`)** -> implied `zp_off = +3.58 ± 9.61 μas` (`+0.75σ` from Primary `v2`; `G 6–11.5`: `N=44`, `-2.47 ± 9.82 μas`). *(Note: `Stassun+2016` EBs are mostly `G ∈ [5.5, 11.0]`, matching Cepheid magnitudes, though `plxEB` relies on bolometric flux/radius calibrations.)*
  - **Groenewegen (2021) VLBI/HST (`J/A+A/654/A20`):** `N = 46` bright `G < 13` implied `zp_off = +15.16 ± 51.03 μas` (`-0.04σ` from `v2`); high-precision `e_plx < 0.10 mas` (`N = 8`): `+36.13 ± 19.56 μas`.
- **Pre-Registered Gate Outcomes (`scripts/46`):** `Z1 = False` (`N_blue_ms = 69 < 80`), `Z2 = True`, `Z3 = True`, `Z4 = True`, **`ALL_4_GATES_PASS = False`**.

---

## BINDING AUDIT QUESTIONS (ANSWER BOTH EXPLICITLY AND CONCISELY)

1. **Question 1 (`gaia_dr4_aenfree_eccentric_epoch_search_v3`):** Does `v3` — having now passed ALL 5 locked clauses (`ALL_5_CLAUSES_PASS = True`, 0-byte post-lock diff, `N = 558` across 12/12 pix, 0 overlap with 2,259 prior stars, plus pre-registered V6 external follow-up showing `11/17` LPV/Mira/AGB + `3/17` non-LPV RV/SIMBAD binaries + `1/17` 183d alias + `2/17` unexplained across `1,379` stars) — merit promotion from `PROVISIONAL` to **`QUALIFIED`** in the DDRA ledger under its exact locked envelope? State **YES** or **NO**, and provide any mandatory verbatim claim-boundary caveat (including LPV/Mira trigger composition, prior 6th-holdout 3-way split failure, `V3 q99 = +18.23`, and `V5 P_ex = 87.0%`).
2. **Question 2 (`gaia_dr4_bright_red_zp_chain_v2`):** Given `ALL_4_GATES_PASS = False` (`Z1` failed `N_blue_ms = 69 < 80`, 93% WD dominance with `±29.4 μas` Blue-MS check, and the DR4 `pseudocolour` 5p/6p flag bug), confirm whether `gaia_dr4_bright_red_zp_chain_v2` MUST remain strictly **`PROVISIONAL`** (NOT `QUALIFIED`) in the DDRA ledger, and specify what exact claim boundary is justified regarding (a) elimination of the Phase-4 Chain A (`+41.1 μas`) red-extrapolation artifact and (b) the `Stassun+2016` EB (`+3.58 ± 9.61 μas`) validation.
3. **Filesystem / Verification Check (for read-only sandbox evaluators):** Verify `git diff 6d0e670` (0-byte post-lock diff on locked scripts), `17/17` SHA-256 hashes in `pre_registration/MANIFEST_P6.sha256`, zero overlap with the `2,259`-star blacklist, and spot-check/replay `p6_v3_7th_all_trials.parquet` & `p6_v3_7th_inflated_calib_per_star.parquet` offline from `data/p6_v3_7th_consumed_transits.parquet`.


---

## PART C — VERBATIM BLIND AUDIT: OPENAI CODEX (`gpt-6.1-sol`, high, read-only sandbox)

**1. Q1: NO to ledger promotion under the lock as written. Technically, v3 passes all five method-specific gates.**

The [locked governance rule](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/pre_registration/PHASE6_PREREGISTRATION_LOCK.json:4) explicitly states:

> “Promotion to QUALIFIED strictly requires BOTH locked pass booleans == True AND unanimous Claude Opus + OpenAI Codex approval.”

The second milestone’s boolean is false. Consequently, the current record supports **v3 technical PASS**, but does not authorize promotion under that literal joint rule. A per-method interpretation would support my technical approval of v3; that interpretation must not silently replace the archived governance requirement.

Mandatory claim-boundary text for any eventual qualification:

> “Qualification applies only to the frozen v3 candidate-search procedure and its locked selection envelope: G=8.5–16, unified ASA IPD-clean selection, blind non-NSS RUWE<1.20, n_tr≥30, k_sys=1.33, ΔBIC>16, and reported orbital scope 10–400 days. Across three holdouts, 11/17 triggers are LPV/Mira/AGB-associated; follow-up classifications do not remove any V2 triggers or establish binary purity. The sixth holdout failed its locked three-way sub-band criterion; the seventh passes its prospectively locked two-stratum criterion, without establishing the narrower sub-band guarantee. V3 q99=+18.23 exceeds the threshold: the specified FPR≤2.5% and upper-limit≤5% criteria pass, without demonstrating a 1% FPR. V5 exact-period recovery is 60/69=87.0%, above its 85% gate, with only 10 low-RUWE validation objects. Combined results remain descriptive.”

Additional limits: the seventh-holdout null hosts comprise **288 Mid and only 12 Clean** stars. The three non-LPV RV/SIMBAD cases include one catalogued spectroscopic binary and two RV-supported candidates; alias proximity likewise does not prove a scan-law origin.

**2. Q2: YES, the ZP chain MUST remain strictly `PROVISIONAL`.**

I reproduced the failed `N_blue_ms=69<80` gate, WD dominance, and the ineffective 5p/6p classification.

The justified claims are:

- **Chain A:** The blue bridge removes the need for the particular red-to-QSO colour extrapolation and favors a correction near **+13.06±8.28 μas**, consistent with Chain B. It does **not conclusively establish** that the entire +41.1 μas estimate was an extrapolation artifact. The quoted discrepancy is nominally 2.31σ, with shared-anchor covariance and WD-to-MS transfer unresolved. The ±29.4 μas MS comparison cannot establish equivalence.
- **EB check:** The clipped **45-object** result implies **+3.58±9.61 μas**, consistent with the primary estimate at nominally 0.75σ. This is an external consistency check conditional on matching, selection, clipping and EB calibration. It does not independently validate the complete chromatic chain or the derived H₀.

**3. Filesystem verification: PASS for the requested integrity and replay checks.**

- Frozen scripts and lock: **0-byte diff** against `6d0e670`; the complete repository diff is nonzero because results and audit materials were subsequently added.
- Manifest: **17/17 SHA-256 matches**; all four preregistered script hashes also match.
- Reconstructed blacklist: **2,259 unique IDs**, with **zero overlap** in the seventh-holdout catalog, trials, calibration or consumed transits.
- Offline replay: **1,242/1,242 trials**, including seeded nulls and injections, reproduced with zero numerical-field mismatches.
- Calibration replay: **1,674/1,674 z values** and **558/558 χ² values** reproduced exactly.
- The combined **1,379 stars, 17 triggers, 14 in-scope triggers and 12/900 null detections** also reproduce.

No ledger or project files were modified. The requested project diary could not be saved because this environment permits filesystem reads only.

---

## PART D — VERBATIM BLIND AUDIT: CLAUDE OPUS (`--model opus --effort medium`, blind)

# Phase-6 Independent Audit: Rulings

**Scope note:** I ran no commands in this review. These rulings rest only on the numbers in the dossier. Question 3 is therefore **not verified** by me; the commands to verify it are below.

---

## Question 1: `gaia_dr4_aenfree_eccentric_epoch_search_v3`

**Ruling: YES, promote to `QUALIFIED`, only within the exact locked envelope and with the mandatory caveat below.**

**Why YES:**
- The 7th holdout was pre-registered before execution and the locked scripts show a 0-byte post-lock diff.
- The sample is disjoint from all prior stars, covers 12 of 12 pixels, and passed all 5 locked clauses.
- The non-confirmatory pooled result across the 5th, 6th and 7th holdouts (17/1,379 = 1.23%, u95 1.97%; nulls 12/900 = 1.33%) supports a calibrated false-alarm rate. It does not depend on any single holdout.

**Concerns that must be carried in the caveat, not dropped:**
1. **Optional stopping.** This is the third confirmatory attempt. The 5th passed, the 6th failed, the 7th passed. Repeating confirmation after a failure raises the chance that a pass happens by luck. The pooled 3-holdout numbers reduce this concern but do not remove it.
2. **The failure from the 6th holdout recurred; it was not resolved.** Option B returned to the two coarse strata. In the 7th holdout, the diagnostic `[11.0, 12.5)` sub-band again gave 3/126 (u95 6.77%). Combining 6th and 7th gives 6/252 = 2.38%, with Wilson u95 ≈ **5.10%**. That still exceeds the 5.0% per-band bar. The locked criteria passed because the stratification is coarser, not because this band became clean.
3. **Few triggers are companions.** Of 17 triggers, only 3 are supported binaries; 11 are LPV/Mira/AGB stars. The pipeline is qualified as a **calibrated blind trigger with a bounded false-alarm rate**. It is not qualified as a companion detector.

**Mandatory verbatim caveat:**

> "`v3` is QUALIFIED solely as a blind eccentric-epoch trigger with a calibrated false-alarm rate within its exact locked envelope (`G ∈ [8.5, 16.0]`, `P ∈ [10, 400] d`, unified non-NULL ASA IPD `ipd_ha < 0.15` & `ipd_mp ≤ 2`, `ruwe_asa < 1.20`, `n_tr ≥ 30`, `k_sys = 1.33`, `thr = 16.0`, frozen `p3_epoch_engine.py` SHA `42f12af7…`). Qualification follows a third confirmatory attempt: the 6th holdout FAILED its locked 3-way per-sub-band V2 criterion, and the `[11.0, 12.5)` sub-band re-exhibited 3/126 (u95 6.77%) in the 7th holdout, combined 6/252 (u95 ≈ 5.1%), above the 5% per-band bar. Between-holdout homogeneity is marginal (χ² p = 0.066). Of 17 blind triggers across 1,379 stars, 11 are LPV/Mira/AGB stars, 3 are non-LPV spectroscopic binaries, 1 is a 180 d scan-law alias, and 2 are unexplained. Triggers MUST NOT be reported as companion detections without external confirmation, and the trigger set is LPV-dominated at `G ≈ 8.5–12.5`. The 7th-holdout matched-null sample `q99(ΔBIC_ecc) = +18.23` exceeds the threshold of 16.0, so the threshold does not correspond to a 1% per-star false-alarm rate. V3 passed on FPR = 2.00% (u95 4.29%). V5 known-orbit `P_ex<5%` was 87.0%, just above the 85% gate and below the 5th (95.1%) and 6th (96.1%) holdouts."

**Recommendation:** Before any population-level use, pre-register an LPV veto (`phot_variable_best_class == 'LPV'`) as a future locked clause. Do not apply it retroactively.

---

## Question 2: `gaia_dr4_bright_red_zp_chain_v2`

**Ruling: CONFIRMED. It MUST remain strictly `PROVISIONAL`.**

Reasons:
- Z1 failed (69 < 80), so `ALL_4_GATES_PASS = False`.
- The pre-registered 5p/6p split was never performed because of the `pseudocolour` flag bug (2,378/2,378 flagged 6p). That is an unexecuted locked analysis, not a minor deviation.
- 92.6% of secondaries are white dwarfs. The Blue-MS cross-check (±29.4 μas) cannot detect a WD-specific offset of about 10–25 μas.

**(a) Claim boundary on the Phase-4 Chain A (+41.1 μas) artifact:**

> "A direct, zero-colour-extrapolation blue bridge at QSO colour gives `zp_off = +13.06 ± 8.28 μas`. This is consistent with Phase-4 Chain B (+0.30σ) and in 2.31σ tension with Chain A. It is **evidence**, not proof, that Chain A's offset arose from linearly extrapolating the red M-dwarf bridge to QSO colour. The result is **conditional on WD-dominated secondaries sharing the parallax zero-point of main-sequence stars and QSOs at that colour**, which remains untested at the required precision (Blue-MS overlap N = 42, ±29.4 μas)."

Do not say "eliminated". The colour extrapolation was replaced by a change of population, and that change has not been validated.

Two further limits on the chromatic profile:
- The `[1.5, 2.0)` bin (−20.07 ± 5.77) and the hinge model (Δχ² = 4.80, p = 0.028) appear to be post hoc. They must be labelled exploratory and must not be used to set the zero-point.
- The H₀ values are sensitivity figures only, not H₀ determinations.

**(b) Claim boundary on the Stassun+2016 EB validation:**

> "45 IPD-clean detached EBs (median `G = 9.04`, the Cepheid magnitude range) give `DR4_corr − plx_EB = −3.58 ± 9.61 μas`. This is consistent with the v2 primary (0.75σ), with Chain B, and with zero. It disfavours Chain A at about 2.4σ, an independent non-Gaia result. It **cannot distinguish v2 from Chain B** (they differ by 2.6 μas against a 9.6 μas error). EB parallaxes depend on surface-brightness and bolometric calibrations, and the 3.5-MAD clip (54 → 45) must be disclosed. Groenewegen (2021) VLBI/HST (±51 μas) is uninformative."

---

## Question 3: Filesystem verification

**Status: NOT PERFORMED.** I executed no commands in this review, so I cannot attest to the diff, hashes, overlap or replay.

**One finding from the workspace snapshot:** `data/`, `figures/` and `manuscript/` are **untracked** in git. That means `data/p6_v3_7th_consumed_transits.parquet` is not git-committed. Its integrity rests entirely on whether it appears in `MANIFEST_P6.sha256`, so confirm that first.

Commands to run (Bash):

```bash
# 1. Post-lock diff on locked scripts (expect empty output)
git diff 6d0e670 -- scripts/45_* scripts/46_* scripts/p3_epoch_engine.py scripts/dr4_lib.py | wc -c
sha256sum scripts/p3_epoch_engine.py   # expect 42f12af7…e7e2

# 2. Manifest (expect 17/17 OK); confirm the consumed-transits parquet is listed
sha256sum -c pre_registration/MANIFEST_P6.sha256
grep -c . pre_registration/MANIFEST_P6.sha256
grep consumed_transits pre_registration/MANIFEST_P6.sha256

# 3. Blacklist overlap, then 4. offline replay from the transit archive
#    (point to the actual blacklist file and the replay entry point in scripts/45_*)
```

I can run these and report actual outputs (pass or fail) if you want. Q3 should not be signed off until that is done.

