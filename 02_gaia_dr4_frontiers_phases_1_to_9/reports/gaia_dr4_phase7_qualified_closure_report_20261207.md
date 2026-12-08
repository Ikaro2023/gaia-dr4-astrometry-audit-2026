# Gaia DR4 Frontiers (Fáze 7) — Jednomyslná DDRA kvalifikace `v4` (`V4_INDEPENDENT_REPLICATED`), LMC audit `ZP-v3` a kompletní publikační PDF

> [!IMPORTANT]
> **Dosažen první jednomyslný `QUALIFIED` (`V4_INDEPENDENT_REPLICATED` / `PROMOTED_CONFIRMED`) zápis v kryptografickém DDRA ledgeru (nulový override napříč všemi 7 fázemi!):**
> Metoda **`gaia_dr4_aenfree_eccentric_epoch_search_v4`** (samostatný zámek [PHASE7_V4_STANDALONE_LOCK.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/pre_registration/PHASE7_V4_STANDALONE_LOCK.json), commit `2058e87`, `0`-bajtový post-lock diff, všech `18/18` manifestových souborů včetně replay parquetů archivováno v gitu `0e7f82d`) prošla **5/5 uzamčenými klauzulemi**, byla **bitově identicky přehrána offline OpenAI Codexem (`1 228 × 30` polí trialů, `543 × 10` kalibrací, `0` překryv s `2 901` předchozími hvězdami)** a získala **jednomyslné schválení Claude Opus (`YES`) + OpenAI Codex (`YES`)** → formálně povýšena v DDRA na **`V4_INDEPENDENT_REPLICATED` / `PROMOTED_CONFIRMED` (`seq 122–123`)**. Kompletní DDRA řetězec je kryptograficky ověřen (`seq = 125`, `098870a1...17e`, `passed: true, issues: []`).

---

## 1. Jednomyslně kvalifikovaná metoda: `gaia_dr4_aenfree_eccentric_epoch_search_v4` (8. disjunktní holdout)

Skript [50_p7_v4_lpvveto_8th_holdout_qualified.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/50_p7_v4_lpvveto_8th_holdout_qualified.py) zavedl přesně oba předem zaregistrované požadavky z Fáze 6 (jednotné katalogové veto `phot_variable_best_class != 'LPV'`, které předem vyřadilo `75` LPV ze slepého poolu a `0` z IPD-clean NSS drah, + vyvážený výběr `150 Mid + 150 Clean` hostů pro nuly V3) na `36` zcela nových shardech (`pool[14:17]`, `12/12` pixelů, `52 861` tranzitů):

| Klauzule | Uzamčená mez (`PHASE7_V4_STANDALONE_LOCK.json`) | Výsledek 8. holdoutu (`N = 543`, `0` překryv s `2 901` hvězdami) | Verdikt |
|---|---|---|---|
| **V1 Kalibrace** | `std(z)` (`OE, TB, SD`) v `[0.60, 1.25]` | `Mid` (`N=269`, 12/12): `0.794 / 0.794 / 0.812`; `Clean` (`N=274`, 12/12): `0.780 / 0.795 / 0.749` | **PASS** |
| **V2 Slepé triggery** | Pooled `<= 2.5 %` & `u95 <= 5.0 %`; oba zamčené straty `N >= 240` & `u95 <= 5.0 %` | **Pooled:** All-P **`7/543 = 1.29 %`** (`u95 = 2.64 %`), In-Scope **`6/543 = 1.10 %`** (`u95 = 2.39 %`). **`Mid`:** `4/269` (`u95 = 3.76 %`). **`Clean`:** `3/274` (`u95 = 3.17 %`), In-Scope `2/274` (`u95 = 2.62 %`). **I obě úzká diagnostická sub-pásma prošla `u95 <= 5 %`:** `[11.0, 12.5)` `1/130` (`u95 = 4.23 %`), `[12.5, 16.0]` `2/144` (`u95 = 4.92 %`)! | **PASS** |
| **V3 Vyvážené nuly** | `300` nul (`150 Mid + 150 Clean` různých hostů): `FPR <= 2.5 %` & `u95 <= 5.0 %` | **`2/300 = 0.67 %`** (`u95 = 2.40 %`; `1 Mid + 1 Clean`), **`q99 = +14.46 < 16.0`** | **PASS** |
| **V4 Injekce** | `300` hostů (`150 Mid + 150 Clean`): pooled `>= 85 %` & `P_ex >= 90 %` | **Pooled:** **`167/169 = 98.8 %`**, **`P_ex = 94.0 %`** (`Mid 77/79 = 97.5 % / 96.1 %`; `Clean 90/90 = 100.0 % / 92.2 %`) | **PASS** |
| **V5 Známé NSS** | ASA IPD-clean & ne-LPV NSS (`N >= 15`): recall `>= 90 %`, `P_ex >= 85 %` | **`51/51 = 100.0 %`**, **`P_ex = 50/51 = 98.0 %`** (sub-RUWE `<1.20`: `1/1`, kombinovaně `17/17` přes holdouty 5–8) | **PASS** |
| **Auditoři + Replay** | Samostatný zámek, `0`-byte diff, replay, jednomyslné schválení | **Claude Opus: `YES` + OpenAI Codex: `YES` + bitově identický replay `1 228×30` & `543×10`** | **`QUALIFIED (V4)`** |

![Phase-7 samostatný 8. holdout v4 — 5/5 PASS a jednomyslná kvalifikace](C:/Users/OFFICE3/.gemini/antigravity/brain/0ff9f9f4-542b-4c4a-8f61-02dd7f282100/fig_p7_1_v4_lpvveto_qualified.png)

> [!NOTE]
> **Povinná hranice tvrzení (doslovně z obou auditů a z DDRA `seq 122–123`):** `v4` je kvalifikována **výhradně jako kalibrovaný slepý astrometrický trigger** v přesné zamčené obálce (`G ∈ [8.5, 16.0]`, `P ∈ [10, 400] d`, ASA `ipd_ha < 0.15` & `ipd_mp <= 2`, ne-LPV, `ruwe_asa < 1.20`, `n_tr >= 30`, `k_sys = 1.33`, `ΔBIC_ecc > 16`). Nejde o ověřený katalog čistých dvojhvězd: v 8. holdoutu má jednoznačnou RV podporu **`1/7`** triggerů (`HD 137556B`, `rv_renormalised_gof = 6.80`; u `1214265599078756224` je `rv_gof = NaN` a chyba `5.75 km/s` při `G = 15.86` je běžná), `1/7` je alias `91.3 d` (`HD 268716`) a `3/4` nevysvětlených mají optické sousedy do `2.3"–2.6"`. V5 testuje převážně vysoké `RUWE >= 1.2` (`N = 1` pod `1.20` v 8. holdoutu), katalogové LPV veto nezaručuje absenci nekatalogizovaných LPV a adaptivní vývoj přes 8 holdoutů (`v1 → v4`) je plně přiznán.

---

## 2. Samostatná metoda `gaia_dr4_bright_red_zp_chain_v3` (LMC + Blue WB + DR4 `code 95` → `PROVISIONAL`)

Skript [51_p7_lmc_and_blue_bridge_zp_v3.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/51_p7_lmc_and_blue_bridge_zp_v3.py) (samostatný zámek [PHASE7_ZPV3_STANDALONE_LOCK.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/pre_registration/PHASE7_ZPV3_STANDALONE_LOCK.json)) nasbíral **`N = 24 440` čistých ASA hvězd** v 6 antipodálních prstencích vnějšího LMC (`r ~ 3.5°`):
- **Univerzální Gaia DR4 `astrometric_params = 95`:** Ověřeno na `2 378/2 378` celooblohových modrých WB i `24 440/24 440` hvězdách LMC (v DR4 neexistuje oddělený `5p` vs. `6p` split jako v DR3). V LMC koreluje paralaxa s `δν_eff = pseudocolour − nu_eff` na **`+5.22σ`** (`+233.1 ± 44.6 μas/μm⁻¹`), přičemž rozdíl mediánů WD vs. LMC je `+0.0091 μm⁻¹` (`~2.1 μas`).
- **Výsledky bran `Z1–Z4` (všechny `True`, bitově identicky reprodukováno Codexem):** LMC střední (`N = 9 470`, `+23.04 ± 0.20 μas`, `+2.88 ± 5.86 μas` / `+0.49σ` vůči `Pietrzyński+2019` `20.16 ± 0.22 μas`), LMC slabé `[0.15, 1.15]` (`N = 5 537`, `+24.10 ± 1.50 μas`, `Δπ_LMC = -1.05 ± 1.51 μas`, rozdíl oproti modrým WB `-3.72 ± 3.51 μas` = `-1.06σ`), výsledný `zp_off = +13.06 ± 8.28` (celooblohový WB) / `+9.34 ± 7.80` (LMC) / `+10.03 ± 7.77 μas` (spojený; citlivost SH0ES `H_0 = 75.52 ± 1.58`), ve shodě se `Stassun+2016` EB (`+3.58 ± 9.61 μas`, `+0.47σ` až `+0.75σ`).

![Phase-7 vnější LMC ne-WD most, 5směrná shoda nulového bodu paralaxy a DR4 astrometric_params=95 audit](C:/Users/OFFICE3/.gemini/antigravity/brain/0ff9f9f4-542b-4c4a-8f61-02dd7f282100/fig_p7_2_lmc_blue_zp_v3_qualified.png)

> [!WARNING]
> **Dělený verdikt auditorů (Codex `YES` s úzkou výhradou / Claude Opus `NO`) → zaregistrováno striktně `PROVISIONAL` (`seq 124–125`, nulový override):** Oba auditoři nezávisle odhalili, že **`82.7 %` inverzně-varianční váhy LMC vzorku v `[0.15, 1.15]` leží v `[0.9, 1.15]` (red-clump/RGB hvězdy)**, zatímco barevně spárovaný modrý bin `[0.2, 0.6)` dává `-14.02 ± 5.21 μas` (nedosahuje `<= 4.5 μas` přesnosti testu WD vs. MS). Dále LMC pokrývá jen jednu oblast oblohy s nerovnými vahami antipodálních polí (`E: 5.5 %` vs. `20.5 %`), absolutní posun LMC `+2.88 μas` prochází jen přes `5.85 μas` floor a hodnoty `H_0` jsou výhradně citlivostní.

---

## 3. Finální publikační balík a kompletní artefakty (commit `8439325`)
- **Hotový 5stránkový tiskový PDF rukopis (všech 7 fází, 4 publikační obrázky, souhrnná tabulka a kompletní reference):** [gaia_dr4_frontiers_20261207.pdf](file:///C:/Users/OFFICE3/.gemini/antigravity/brain/0ff9f9f4-542b-4c4a-8f61-02dd7f282100/gaia_dr4_frontiers_20261207.pdf) (kopie v repozitáři: [manuscript/gaia_dr4_frontiers_20261207.pdf](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/manuscript/gaia_dr4_frontiers_20261207.pdf))
- **Zdrojový LaTeX + BibTeX (validovaný pro Overleaf / TeX Live):** [gaia_dr4_frontiers_20261207.tex](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/manuscript/gaia_dr4_frontiers_20261207.tex) + [references.bib](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/manuscript/references.bib)
- **Neměnný auditní balík Fáze 7 (`SHA-256 = 7a6d7045...39c`, `18/18` git-archivovaných souborů):** [PHASE7_DUAL_AUDIT_BUNDLE_20261207.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/council/PHASE7_DUAL_AUDIT_BUNDLE_20261207.md)
- **DDRA potvrzení zápisu (`seq 122–125`, `v4` = `V4_INDEPENDENT_REPLICATED` / `PROMOTED_CONFIRMED`, `passed: true, issues: []`):** [ddra_phase7_writeback_receipt.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/results/ddra_phase7_writeback_receipt.json)
