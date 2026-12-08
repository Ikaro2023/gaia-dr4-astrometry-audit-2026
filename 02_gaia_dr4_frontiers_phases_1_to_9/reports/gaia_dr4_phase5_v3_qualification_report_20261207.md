# Gaia DR4 Frontiers — Závěrečný report Fáze 5: Jednotná IPD obálka `all_source_astrometry`, předregistrovaná kvalifikace `v3` a 6. konfirmační replikace

> [!IMPORTANT]
> **Konečný jednomyslný verdikt přísně slepého duálního auditu (Claude Opus + OpenAI Codex `gpt-6.1-sol`) — 100 % respektován bez jediného přepsání selhavšího zámku:**
> - **`gaia_dr4_aenfree_eccentric_epoch_search_v3` → `PROVISIONAL` (`DDRA seq 111–112`, `RETAIN_ACTIVE_CANDIDATE`):**
>   - **5. disjunktní holdout (`v3`, commit `5a4696d`, 0 bajtů post-lock diff, `N = 418` ne-NSS + `41` IPD-čistých NSS):** splnil **5/5** předregistrovaných klauzulí a OpenAI Codex jej nezávisle ověřil **bit-za-bitem offline** (`18/18` → `25/25` SHA-256 hashů, **`1 084/1 084` běhů** a **`1 254/1 254` split-half `z`-skóre** přesně reprodukováno z archivovaných tranzitů `data/p5_v3_consumed_transits.parquet`) s verdiktem **Q1 = YES** pro 5. holdout samotný.
>   - **Nedotčená 6. konfirmační replikace (`v3-rep`, commit `97664b1`, nulová změna prahů či obálky, `0` překryv s `1 799` dřívějšími hvězdami, `39 925` archivovaných tranzitů):** čistě replikovala **V1** (kalibrace ve všech 3 souvislých pásmech včetně dřívější mezery `11.00–11.64`), **V2 sdruženě** (`8/403 = 1.99 %`, `u95 = 3.87 %`; v rozsahu `[10, 400 d]` `7/403 = 1.74 %`), **V3** (**`2/300 = 0.67 %`**, `q99 = +14.10 < 16.0`), **V4** (`174/180 = 96.7 %`, `P_ex = 92.0 %`) i **V5** (`51/51 = 100.0 %`, `P_ex = 96.1 %`). Protože však v zamčeném 3-pásmovém rozdělení (`N ≈ 126–133` na pásmo) přesáhly horní 95% Wilsonovy meze V2 hodnotu `5.0 %` (`3/133 → u95 = 6.42 %`, `3/126 → u95 = 6.77 %`, in-scope `2/126 → u95 = 5.60 %`) a mezi 5. a 6. holdoutem se objevil rozdíl četnosti spuštění (`1/418` vs. `8/403`, Fisher `p = 0.0188`), **oba auditoři jednomyslně odmítli přepsat selhavší předregistrovaný boolean `ALL_5_CLAUSES_PASS = False` a metoda zůstává poctivě v `PROVISIONAL`.**

---

## 1. Kompletní předregistrovaný vývojový řetězec (`v1` → `v2` → `v2.1` → `v3` → `v3-rep`)

Celá linie proběhla v dedikovaném repozitáři [gaia_dr4_frontiers_20261207](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207) s nulovým post-lock `git diff` na všech zamčených skriptech a s plně archivovanými tranzitními vstupy pro 100% offline přehrání:

| Verze & zámek | Rozsah & práh | Výsledek zamčeného běhu | Klíčové vědecké zjištění |
|---|---|---|---|
| **`v1`** (`8a0d1aa`, [30](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/30_p4_gate_p2d_epoch_qualified.py)) | `G < 16`, bez IPD řezu, `thr = 10.0` | **FAIL** (Klauzule 3) | Reálné spuštění `9/295 = 3.05 %`; odhalena mezera `RUWE < 1.2` (všech `9/9` mělo `ipd_ha ≥ 0.175`). |
| **`v2`** (`3fbdf2e`, [30b](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/30b_p4_v2_ipd_clean_confirmatory_holdout.py)) | `G ∈ [5, 16]`, `gaia_source` IPD, `thr = 10.0` | **PROVISIONAL** | Prospektivní V2 prošlo (`2/302 = 0.66 %`), ale `gaia_source` nechává `ipd_ha = NULL` u NSS orbit (`0/22` v obálce). |
| **`v2.1`** (`97b8589`, [38](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/38_p5_v21_full_qualification_battery.py)) | `G ∈ [5, 16]`, jednotná nenulová `all_source_astrometry` IPD, `thr = 10.0` | **FAIL** (V2 & V3) | V1, V4 (`280/282 = 99.3 %`, `366` hostitelů) a V5 (`54/54 = 100 %` IPD-čistých NSS, `4/4` sub-RUWE) prošly; **selhaly jasné gatované `G < 8.5` (`5/72 = 6.94 %`)** a nuly při `thr = 10.0` (`8/300 = 2.67 %`, `q99 = +12.52`). Zachováno v DDRA (`seq 110`). |
| **`v3` (5. holdout)** (`5a4696d`, [39](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/39_p5_v3_final_qualified_holdout.py)) | `G ∈ [8.5, 16.0]`, jednotná `all_source_astrometry` IPD, **`thr = 16.0`** | **5 / 5 PASS** (`ALL_5_CLAUSES_PASS = True`) | V1 pass, V2 **`1/418 = 0.24 %`** (`Mid 1/202`, `Clean 0/216`), V3 `4/300 = 1.33 %` (`q99 = +16.12`), V4 `163/167 = 97.6 %`, V5 `41/41 = 100 %` (`5/5` sub-RUWE). Codex: **YES** (`1 084/1 084` offline replay); Claude požádal o nedotčenou 6. replikaci. |
| **`v3-rep` (6. holdout)** (`97664b1`, [42](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/42_p5_v3_untouched_frozen_replication.py)) | Totožné zamčené parametry `v3` (nulová změna prahů/řezů), 3 souvislá pásma | **FAIL na 3-pásmovém V2 `u95`** (`ALL_5_CLAUSES_PASS = False`) | Prošly V1 (`3/3` pásma včetně `11.0–12.5`), **sdružené V2 (`8/403 = 1.99 %`, `u95 = 3.87 %`)**, **V3 (`2/300 = 0.67 %`, `q99 = +14.10`)**, V4 (`174/180 = 96.7 %`), V5 (`51/51 = 100 %`), ale 3 menší podbiny (`N ≈ 130`) měly `u95 = 6.42 %` (`3/133`) a `6.77 %` (`3/126`), a četnost spuštění se mezi 5. a 6. vzorkem lišila (`p = 0.0188`). |

![Fáze 5 kvalifikace a 6. replikace vyhledávače orbit v3](/C:/Users/OFFICE3/.gemini/antigravity/brain/0ff9f9f4-542b-4c4a-8f61-02dd7f282100/fig_p5_1_v3_full_qualification.png)

---

## 2. Závazné auditní výhrady a ověřená deskriptivní evidence

V souladu s povinnými verbatim podmínkami obou auditorů ([PHASE5_V3_DUAL_AUDIT_BUNDLE_20261207.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/council/PHASE5_V3_DUAL_AUDIT_BUNDLE_20261207.md), `SHA-256: 74a01777...`) platí tato přesná omezení:

1. **Proč zůstává `v3` v `PROVISIONAL`:** Nedotčený 6. holdout (`97664b1`) splnil V1, sdružené V2 (`8/403 = 1.99 %`, `u95 = 3.87 %`; v rozsahu `[10, 400 d]` `7/403 = 1.74 %`, `u95 = 3.54 %`), V3 (`2/300 = 0.67 %`, `u95 = 2.40 %`, `q99 = +14.10`), V4 (`174/180 = 96.7 %`, přesná `< 5 %` obnova `92.0 %`) i V5 (`51/51 = 100.0 %`, přesná `< 5 %` obnova `96.1 %`), ale nesplnil zamčenou sub-pásmovou podmínku V2 `u95 ≤ 5.0 %` v `[8.5, 11.0)` (`3/133`, `u95 = 6.42 %`) a `[11.0, 12.5)` (`3/126`, `u95 = 6.77 %`; v rozsahu `[10, 400 d]` `2/126`, `u95 = 5.60 %`).
2. **Deskriptivní souhrn 5. + 6. holdoutu (nekonfirmační):** Napříč `821` disjunktními ne-NSS hvězdami (`12/12` pixelů, největší sousední mezera v magnitudě je `0.114516 mag` mezi `G = 13.161` a `13.276`) je sdružená četnost spuštění `9/821 = 1.10 %` (`u95 = 2.07 %`), syntetické nuly dávají `6/600 = 1.00 %` (`u95 = 2.16 %`), empiricko-reziduální injekce `337/347 = 97.1 %` (`P_ex = 91.7 %` přes `600` unikátních hostitelů) a IPD-čisté NSS orbity `92/92 = 100.0 %` (`88/92 = 95.7 %` přesná `< 5 %` obnova, `6/6` sub-`RUWE < 1.2`). Rozdíl mezi 5. (`1/418`) a 6. (`8/403`) holdoutem (`Fisher p = 0.0188`) zůstává neobjasněn (zda jde o kolísání skutečných sub-NSS průvodců, nebo reziduální nestabilitu V2).
3. **Semantika V2 a kandidát `5941365600765264128`:** V2 měří četnost kandidátních spuštění na ne-NSS zdrojích (nikoli ověřený FPR izolovaných hvězd). Jediný kandidát 5. holdoutu (`5941365600765264128`, `P = 360.0 d`, `ΔBIC_ecc = +132.6`) leží poblíž ročního aliasu a bez externího ověření zůstává nepotvrzeným spuštěním.
4. **Cesta k případnému plnému `QUALIFIED` v budoucnu:** Jediný čistý krok (Option B dle Claude Opus): předregistrovat 7. disjunktní holdout s dostatečnou velikostí každého pásma (`N ≥ 250` na pásmo, aby skutečná četnost ~1–2 % mohla spolehlivě dosáhnout `u95 ≤ 5.0 %`) + volitelná externí RV/NSS prověrka spuštěných kandidátů.

---

## 3. Kryptografická účtenka DDRA a git stav

- **DDRA Ledger (`D:\BlobMath\BlobMath_20261201\ledgers\ddra_method_feedback.jsonl`):** [ddra_phase5_writeback_receipt.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/results/ddra_phase5_writeback_receipt.json)
  - Přidány záznamy **`seq 110`** (`v2.1` neúspěšný předregistrovaný pokus) a **`seq 111–112`** (registrace a zpětná vazba **`gaia_dr4_aenfree_eccentric_epoch_search_v3`** striktně jako **`PROVISIONAL`** s plnými verbatim výhradami obou auditorů).
  - Ověření celého SHA-256 řetězce (`python -B -m ddra feedback verify`): **`entries = 112`**, `chain_head = f0b6f0b6f051cb59f5308af2daeadcfdfe65eb521aa4d25210599ff2f69426ad`, **`passed: true`**, **`issues: []`**.
- **Manifest a Git:** [MANIFEST_P5_V3.sha256](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/pre_registration/MANIFEST_P5_V3.sha256) (`25/25` SHA-256 ověřeno Codexem), finální commit repozitáře `be498d8`.
