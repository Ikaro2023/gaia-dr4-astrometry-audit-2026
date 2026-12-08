# Gaia DR4 Frontiers (Fáze 1–6) — Finální syntéza, konfirmační uzavření Fáze 6 a publikační rukopis

> [!IMPORTANT]
> **Kryptografická provenience a nulový override napříč 6 fázemi:** Fáze 6 byla před spuštěním kryptograficky uzamčena v gitu (`6d0e67079f2d841165ac28bd9fb7be7aecea9618`, `0`-bajtový post-lock diff na všech 4 zamčených skriptech) a nezávisle slepě auditována **Claude Opus** (`--effort medium`) a **OpenAI Codex `gpt-6.1-sol`** (`reasoning=high`, read-only sandbox). Codex nezávisle ověřil **`17/17` SHA-256 hashů** v [MANIFEST_P6.sha256](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/pre_registration/MANIFEST_P6.sha256), **`0` překryv** s `2 259` předchozími hvězdami a **bitově přesný offline replay všech `1 242 / 1 242` běhů, `1 674 / 1 674` split-half `z`-skóre a `558 / 558` `χ²` hodnot** z archivovaných tranzitů. Všech 6 fází má finální commit `9bf361e` a kryptograficky ověřenou hlavu DDRA ledgeru **`seq = 118`** (`eef73e12...5c`, `passed: true, issues: []`).

---

## 1. Milník 1 (Fáze 6): 7. disjunktní konfirmační holdout `v3` + externí follow-up (Klauzule V6)

Metoda `gaia_dr4_aenfree_eccentric_epoch_search_v3` byla otestována přesně podle **Option B** od Claude Opus v [45_p6_v3_7th_holdout_qualified.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/45_p6_v3_7th_holdout_qualified.py) bez jediné změny parametrů (`k_sys = 1.33`, `thr = 16.0`, `G ∈ [8.5, 16.0]`, jednotný ne-NULL `gaiadr4.all_source_astrometry` IPD řez `ipd_ha < 0.15` a `ipd_mp <= 2`, `ruwe_asa < 1.20` pro slepý výběr, `P ∈ [10, 400 d]`, `n_tr >= 30`), na `36` zcela nových shardech (`pool[11:14]`, `12/12` HEALPix pixelů, `57 750` archivovaných tranzitů) s `0` překryvem vůči `2 259` předchozím hvězdám.

| Klauzule | Uzamčené kritérium (`6d0e670`) | Výsledek 7. holdoutu (`N = 558` slepých, `69` IPD-clean NSS) | Verdikt |
|---|---|---|---|
| **V1 Kalibrace** | `std(z)` (`OE, TB, SD`) v `[0.60, 1.25]` pro oba straty | `Mid [8.5, 11.0)` (`N=288`, 12/12 pix): `0.855 / 0.803 / 0.865`; `Clean [11.0, 16.0]` (`N=270`, 12/12 pix): `0.744 / 0.731 / 0.814` | **PASS** |
| **V2 Slepé triggery** | `N >= 240` na stratum; pooled `<= 2.5 %` & `u95 <= 5.0 %`; oba zamčené straty `u95 <= 5.0 %` | **Pooled:** All-P **`8/558 = 1.43 %`** (`u95 = 2.80 %`), In-Scope **`6/558 = 1.08 %`** (`u95 = 2.33 %`). **`Mid`:** `5/288 = 1.74 %` (`u95 = 4.00 %`), In-Scope `4/288` (`u95 = 3.52 %`). **`Clean`:** `3/270 = 1.11 %` (`u95 = 3.22 %`), In-Scope `2/270` (`u95 = 2.66 %`) | **PASS** |
| **V3 Shodné nuly** | `300` `1.33×` nul na `300` různých hostech: `FPR <= 2.5 %` & `u95 <= 5.0 %` | **`6/300 = 2.00 %`** (`95% CI [0.92 %, 4.29 %]`); pozn.: `q99 = +18.23 > 16.0` a hosté byli `288 Mid / 12 Clean` | **PASS** |
| **V4 Injekce** | `300` empirických Keplerovských injekcí (`150 Mid + 150 Clean`): pooled `>= 85 %` / `P_ex >= 90 %` | **Pooled:** **`174/178 = 97.8 %`**, `P_ex(<5 %) = 92.0 %` (`Mid 97.7 % / 90.7 %`; `Clean 97.8 % / 93.2 %`) | **PASS** |
| **V5 Známé NSS** | In-envelope ASA IPD-clean NSS (`N >= 15`): recall `>= 90 %`, `P_ex >= 85 %` | **`69/69 = 100.0 %`**, `P_ex = 87.0 %`, sub-RUWE (`<1.20`): **`10/10`** (`161/161` a `16/16` kombinovaně přes 5.–7. holdout!) | **PASS** |
| **Celkový boolean** | `ALL_5_CLAUSES_PASS` | **`True` (5/5 technický PASS, 0-bajtový diff, 1 242/1 242 offline replay)** | **PASS** |

![Phase-6 7. konfirmační holdout v3 a externí follow-up všech 17 triggerů](C:/Users/OFFICE3/.gemini/antigravity/brain/0ff9f9f4-542b-4c4a-8f61-02dd7f282100/fig_p6_1_v3_7th_holdout_and_followup.png)

### Klíčový astrofyzikální objev Klauzule V6: Původ všech 17 slepých triggerů (`N = 1 379` hvězd)
Předem zaregistrovaný diagnostický follow-up (Gaia DR4 RVS, fotometrická proměnnost, `5"` optičtí/NSS sousedé, SIMBAD `3"` kužel a scan-law aliasy) všech **17** spuštěných ne-NSS hvězd napříč 5., 6. a 7. holdoutem (`1 379` unikátních hvězd, max mezera `G` jen `0.085 mag`, homogenita `3×2 χ² p = 0.0656`, 6. vs. 7. `p = 0.612`) propojil Program 2 a Program 3:
- **`11 / 17` (`64.7 %` triggerů; `0.80 %` ze všech `1 379` hvězd) jsou LPV / Miry / AGB hvězdy** (včetně katalogových Mir **`V* DL Del`**, **`V* V Oct`** a AGB hvězdy **`IRC +30441`**) — jejich astrometrický signál je skutečný konvekční/pulzační pohyb fotocentra! Právě výskyt LPV/AGB v jasném-středním rozsahu `G ∈ [8.5, 12.5]` vysvětluje, proč diagnostické sub-pásmo `[11.0, 12.5)` opakovaně vykázalo `3/126` (kombinovaně `6/252 = 2.38 %`, `u95 ≈ 5.1 %`).
- **`3 / 17` (`17.6 %`; `0.22 %` ze všech) jsou ne-LPV RVS/SIMBAD spektroskopické dvojhvězdy chybějící v DR4 NSS** — především katalogová SIMBAD spektroskopická dvojhvězda **`BD-13 103`** (`source_id 2375361182363766912`, `NON_VARIABLE`, sub-RUWE `1.154`, `rv_renormalised_gof = 27.14`), slepě zachycená naším enginem při **`P = 134.3 d`, `e = 0.25`, `ΔBIC = +88.8`**, plus `HD 320320` (`σ_RV = 4.72 km/s`) a `251915813490427392` (`σ_RV = 4.25 km/s`).
- **`1 / 17` (`5.9 %`)** leží přesně na půlročním scan-law aliasu `182.6 d` (`TYC 2694-66-1`, `P = 180.0 d`) a pouhé **`2 / 1 379` (`0.15 %`)** zůstávají nevysvětleny (`HD 196344B` s 9 sousedy do `5"` a izolovaný `TYC 5373-1773-1`).

> [!NOTE]
> **Přísný verdikt slepého duálního auditu pro `v3` (nulový override!):** **Claude Opus** hlasoval **`YES` (`QUALIFIED` v přesné zamčené obálce s povinným upozorněním)**. **OpenAI Codex** nezávisle potvrdil **`5/5` technický PASS a bitově přesný replay `1 242/1 242` běhů**, ale upozornil na doslovnou formulaci řádku 4 v [PHASE6_PREREGISTRATION_LOCK.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/pre_registration/PHASE6_PREREGISTRATION_LOCK.json) (*„BOTH locked pass booleans == True“*), kde druhý milník (`ZP-v2`) selhal na bráně `Z1`, a proto hlasoval `NO` pro povýšení v ledgeru pod společným zámkem. Toto doslovné governance pravidlo jsme **100 % respektovali bez tiché reinterpretace**: `v3` má v DDRA zapsán ověřený `5/5` technický úspěch (`seq 116`) a zůstává transparentně ve stavu **`PROVISIONAL`** (`DEVELOPMENT_REVIEW`) s plným zněním výhrad obou auditorů.

---

## 2. Milník 2 (Fáze 6): Modrý slabý most bez barevné extrapolace (`ZP-v2`) + `Stassun+2016` EBs

Skript [46_p6_blue_faint_bridge_zp_v2.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/46_p6_blue_faint_bridge_zp_v2.py) prohledal všech 6 RA pásem katalogu El-Badry+2021 (`WDMS` + modré `MSMS`) a spároval **`N = 2 378` čistých ASA modrých párů přes `12/12` pixelů**, z toho **`N = 1 243` přímo v barevném okně Milliquas QSO (`BP-RP_2 ∈ [0.15, 1.15]`, `med G_2 = 19.15`)**:

- **Přímý modrý most bez barevné extrapolace:** **`Δπ_blue = -4.77 ± 3.17 μas` (`χ²/dof = 1.00`)**; modrý barevný sklon je plochý (`+0.80 ± 5.43 μas/mag`), stabilní v galaktické šířce (`-4.08 ± 4.50 μas`, `-0.91σ`) i v uzlu `G_1 = 15.94` (`posun 2.23 μas`).
- **Řešení `30.7 μas` rozporu Fáze 4:** S Milliquas kotvou `z_QSO(G=19.15) = -5.46 ± 4.82 μas`, 2D jasným WB krokem (`-2.83 ± 1.05 μas`) a prostorovým floor `5.85 μas` vychází **`zp_off_v2 = +13.06 ± 5.86 (měř.) ± 5.85 (prost.) = +13.06 ± 8.28 μas`** (3D WLS: **`+11.91 ± 9.05 μas`**), což odpovídá citlivosti SH0ES `H_0 = 75.99 ± 1.66 km/s/Mpc` (`75.81 ± 1.75` pro 3D WLS). To je v souladu s Větví B (`+10.44`, `+0.30σ`) a v `-2.31σ` napětí s lineární červenou extrapolací Větve A (`+41.12`). V úplném 8binovém profilu (`N = 4 294`, `BP-RP ∈ [-0.5, +4.0]`) klesá globální lineární sklon na `+2.03 ± 1.32 μas/mag`, zatímco explorační zlom u `BP-RP = 1.5` je preferován oproti přímce (`Δχ² = 4.80`, `p = 0.028`).
- **Nezávislý ne-Gaia benchmark `Stassun & Torres (2016)` oddělené zákrytové dvojhvězdy:** Spárováno **`116 / 116`**, z toho **`N = 45` čistých ASA EB po 3.5-MAD ořezu (`54 → 45`, `med G = 9.04` přímo v magnitudě Cefeid)**: **`DR4_corr − plx_EB = -3.58 ± 9.61 μas` (`χ²/dof = 0.79`)** → implikovaný **`zp_off = +3.58 ± 9.61 μas`** (`5×` přesnější než Groenewegen VLBI `±51 μas`!), ve shodě s `v2` (`+0.75σ`) a `~2.4σ` pod Větví A!

![Phase-6 modrý slabý most bez extrapolace, 8binový chromatický profil a Stassun+2016 EB validace](C:/Users/OFFICE3/.gemini/antigravity/brain/0ff9f9f4-542b-4c4a-8f61-02dd7f282100/fig_p6_2_blue_bridge_zp_resolution.png)

> [!WARNING]
> **Jednomyslné výhrady pro `gaia_dr4_bright_red_zp_chain_v2` (zaregistrováno striktně `PROVISIONAL`, `seq 117–118`):** Brána **`Z1` selhala** (`N_blue_ms = 69 < 80`, takže `ALL_4_GATES_PASS = False`). Modrý most je z **`92.6 %` tvořen bílými trpaslíky** (`2 203 / 2 378`), takže závěr proti Větvi A je **podmíněný tím, že WD sdílejí nulový bod paralaxy s hvězdami hlavní posloupnosti a QSO** (překryvný test `Blue_MS` `N = 42`, `±29.4 μas` nemá sílu vyloučit `10–25 μas` WD SED posun). Dále Gaia DR4 vyplňuje `pseudocolour` u všech `2 378` zdrojů, takže plánované rozdělení `5p/6p` přes `pseudocolour.notna()` neproběhlo (`0` vs `2 378`). Zlom u `BP-RP = 1.5` je explorační a hodnoty `H_0` jsou pouze citlivostní.

---

## 3. Syntéza všech 4 programů, negativních výsledků (`DEAD-34..46`) a finálních artefaktů

| Program / Metoda | Finální klíčové zjištění (auditovaně ověřené) | DDRA status (`seq 83–118`) |
|---|---|---|
| **P2: `epoch_search_v3`** | 7. holdout **5/5 technický PASS** (`N=558`, `1 242/1 242` replay); V6 follow-up: `11/17` LPV/Mir, `3/17` SB* (vč. `BD-13 103` sub-RUWE), `2/1 379` nevysvětleno; `161/161` NSS recall | `PROVISIONAL` (`seq 111–112, 116`; nulový override společného zámku) |
| **P1: `zp_chain_v2`** | Modrý most v QSO okně (`N=1 243`) `+13.06 ± 8.28 μas` + `Stassun+16` EB (`N=45`) `+3.58 ± 9.61 μas` (`+0.75σ`); `92.6 %` WD dominance & `Z1` fail (`69 < 80`) | `PROVISIONAL` (`seq 117–118`, jednomyslně Claude + Codex) |
| **P3: Miry (1D-AL)** | Exact total M0 RMS bez RUWE řezu: Miry `0.683 mas` vs. 1-to-1 `<G>`-matched nefiltrované kontroly `0.0532 mas` = **`12.83×`** (`p = 7.90e-4`; gate test pokrývá `G ~ 7.5`) | Uzavřeno (Fáze 4 auditováno) |
| **P4: Široké dvojhvězdy** | Symetrická neomezená `30 kAU / d_pc` `G < 21` izolace (`183 vs 183`): poměr **`1.195 ± 0.122`** (`CI [1.017, 1.479]`, Fisher `p = 0.186`); forward mocks `p_N = 0.060`, `p_Q = 0.179` | **`INCONCLUSIVE`** (uzavřeno) |
| **Negativní výsledky** | Trvale zdokumentováno 13 slepých cest (`DEAD-34..37`, `DEAD-42`, `DEAD-45`, `DEAD-46`: AEN-inflace, scan-law aliasy `1.85–2.86×`, `pair_m1`, `gaia_source` NULL IPD, jasné `G < 8.5` při `thr=10`) | Trvale v DDRA ledgeru |

### Kompletní soubory finálního balíku
- **Publikační LaTeX rukopis (připravený k překladu `pdflatex`/`bibtex` nebo nahrání na Overleaf):** [gaia_dr4_frontiers_20261207.tex](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/manuscript/gaia_dr4_frontiers_20261207.tex) + [references.bib](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/manuscript/references.bib) + [README.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/manuscript/README.md) (ověřeno: 14 spárovaných prostředí, všechny citace i cesty k obrázkům validní).
- **Neměnný duální auditní balík Fáze 6 (`SHA-256 = d71ad029...be7`):** [PHASE6_DUAL_AUDIT_BUNDLE_20261207.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/council/PHASE6_DUAL_AUDIT_BUNDLE_20261207.md) (obsahuje doslovné audity Claude Opus a Codexu + 17souborový manifest).
- **DDRA potvrzení zápisu (`seq 116–118`, `passed: true, issues: []`):** [ddra_phase6_writeback_receipt.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/results/ddra_phase6_writeback_receipt.json).
