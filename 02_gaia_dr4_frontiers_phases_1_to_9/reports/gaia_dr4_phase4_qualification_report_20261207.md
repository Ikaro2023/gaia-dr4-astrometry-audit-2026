# Gaia DR4 Frontiers — Závěrečný report Fáze 4: Kvalifikační baterie, prospektivní konfirmační holdout a finální uzávěrky auditů

> [!IMPORTANT]
> **Jednomyslné závazné verdikty slepého duálního auditu (Claude Opus + OpenAI Codex `gpt-6.1-sol`) — 100 % respektovány bez jednostranného povýšení:**
> - **`gaia_dr4_aenfree_eccentric_epoch_search_v2` → `PROVISIONAL` (DDRA `seq 100–101`):** Prospektivní předregistrovaný konfirmační holdout na **302 zcela nových IPD-čistých hvězdách** (`0` překryv s 555 dřívějšími hvězdami, commit `3fbdf2e` s nulovým post-lock `git diff`) **PROŠEL** branou četnosti spuštění (**`2/302 = 0.66 %`** přes všechny periody, 95% CI `[0.18 %, 2.38 %]`; **`1/302 = 0.33 %`** v rozsahu `[10, 400 d]`; **`0/65 = 0.00 %`** na jasných `G < 8.5`). Oba auditoři jej však jednomyslně ponechali v **`PROVISIONAL`**, protože pozitivní test známých NSS orbit (`22/22`) má v tabulce `gaiadr4.gaia_source` sloupec `ipd_gof_harmonic_amplitude = NULL`, takže `0/22` prošlo implementovanou v2 selekcí a pozitivní citlivost *přímo uvnitř* v2 obálky (včetně mezery `G ∈ (8.5, 11.0)`) ještě musí být změřena.
> - **`gaia_dr4_bright_red_zp_chain_v1` → `PROVISIONAL` (DDRA `seq 102–103`):** Milliquas `Type=='Q*'` kotva (`N = 1 396`, `χ²/dof = 0.97`) i stabilita jasné WB větve v galaktické rovině (`-2.07 ± 1.43 μas`) jsou čisté, ale slabý M-trpasličí most vykazuje **modelově závislou kandidátní barevnou asociaci** (`+16.61 ± 5.16 μas/mag`, `3.22σ` ve 2-regresorovém WLS; `+13.93 ± 5.79 μas/mag`, `2.40σ` po přidání primárních členů `G₁, BP-RP₁`; `+17.48 ± 5.01 μas/mag`, `3.49σ` v robustní Huberově regresi), jež vytváří ~31 μas nejednoznačnost přenosu, kterou hlučná externí VLBI/HST data (`±51 μas`, `χ²/dof = 15.2`) nedokážou rozlišit.
> - **Program 3 (Miry) a Program 4 (široké dvojhvězdy):** Skutečné raw-epoch kontroly bez RUWE řezu potvrdily masivní **12.83×** kontrast v celkovém M0 RMS (`0.683` vs. `0.0532 mas`, Wilcoxon `p = 7.90 × 10⁻⁴`, s přesně zdokumentovanými limity barevného a gate pokrytí); symetrická neomezovaná izolace `G < 21` (`183 vs. 183`) uzavírá procedurální asymetrii `W-1` s poměrem **`1.195 ± 0.122`** (`95% CI [1.017, 1.479]`, Fisher `p = 0.186`), přičemž závěr Newton+triply vs. QUMOND zůstává poctivě **`INCONCLUSIVE`**.

---

## 1. Správa předregistrace, verzování a kryptografická dohledatelnost

Projekt žije v dedikovaném git repozitáři [gaia_dr4_frontiers_20261207](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207). Všechny spouštěcí skripty Fáze 4 byly zahashovány a commitnuty do Gitu ještě před dokončením výpočtů s transparentní historií úprav (bez jediné změny prahů, rozsahů či kritérií úspěchu):

| Git commit | Popis a auditní role |
|---|---|
| `139cd55` | Úvodní kryptografický zámek [PHASE4_PREREGISTRATION_LOCK.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/pre_registration/PHASE4_PREREGISTRATION_LOCK.json) a skriptů `30`, `31`, `32`. |
| `0c7d56b` | I/O a vzorkovací úprava před získáním jakýchkoli výsledků Fáze 4 (`RG-0` po 4 MB blocích pro 305 MB shardy, `TAP_UPLOAD` na ARI_TAP — bez změny prahů či kritérií). |
| `8a0d1aa` | Úprava počtu shardů ve skriptu `30` (`12 → 24` středních RG-0 shardů pro splnění předregistrovaného `N_bright ≥ 50` po zjištění pouhých 37 jasných hvězd před spuštěním orbitální analýzy); následný `git diff 8a0d1aa..HEAD` na `30`, `31`, `32` je **0 bajtů**. |
| `3fbdf2e` | Prospektivní předregistrační zámek [PHASE4_V2_CONFIRMATORY_LOCK.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/pre_registration/PHASE4_V2_CONFIRMATORY_LOCK.json) a [30b_p4_v2_ipd_clean_confirmatory_holdout.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/30b_p4_v2_ipd_clean_confirmatory_holdout.py) před spuštěním (`git diff 3fbdf2e..HEAD` = **0 bajtů**). |
| `488ea11` | Finální commit s neměnným duálním auditním svazkem [PHASE4_DUAL_AUDIT_BUNDLE_20261207.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/council/PHASE4_DUAL_AUDIT_BUNDLE_20261207.md) (`SHA-256: 57d6083a...`), čistým manifestem [MANIFEST_P4.sha256](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/pre_registration/MANIFEST_P4.sha256) (29 čistě Fáze-4 souborů), citlivostními kontrolami a ověřenou účtenkou DDRA (`seq = 103`, `issues: []`). |

> [!NOTE]
> **Upřesnění git provenience (dle auditu Codex & Claude):** Skripty, zámky, JSON výstupy, auditní svazek a `MANIFEST_P4.sha256` jsou verzovány přímo v Gitu; 9 binárních tabulek `data/p4_*.parquet` a 3 grafy `figures/fig_p4_*.png` jsou kryptograficky svázány SHA-256 hashi v commitnutém manifestu (lokálně necommitnuté kvůli velikosti).

---

## 2. Gate P2-D: AEN-free excentrický vyhledávač orbit (`v1` selhání → prospektivní `v2` konfirmační průchod)

Všechna měření byla provedena na zamčeném kanonickém jádru [p3_epoch_engine.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/p3_epoch_engine.py) (`k_sys = 1.33`, práh `ΔBIC_ecc > 10.0`, operační rozsah period `P ∈ [10, 400 d]`).

### 2.1 Výsledky hlavní baterie `v1` ([30_p4_gate_p2d_epoch_qualified.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/30_p4_gate_p2d_epoch_qualified.py), [p4_gate_p2d_epoch_qualified.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/results/p4_gate_p2d_epoch_qualified.json))
- **Klauzule 1 (`1.33×` kalibrace napříč 12/12 base pixely):** Čisté (`N = 240`, `G 9–16`): `std(z)` OE = `0.808`, TB = `0.926`, SD = `0.787`; jasné (`N = 55`, `G < 8.5`): OE = `0.929`, TB = `1.076`, SD = `1.020`.
- **Klauzule 2 (300 systematicky sladěných `1.33×` nul napříč 20 čistými + 20 jasnými scan-laws):** **`5/300 = 1.67 %`** (`95% CI [0.71 %, 3.84 %] ≤ 5.0 %`, čisté `3/160`, jasné `2/140`, `q99 = +10.42`) → **PASS**.
- **Klauzule 3 (Nový disjunktní reálný vzorek `N = 295` bez IPD filtru, 0 překryv s Fází 3):** **`9/295 = 3.05 %`** (`95% CI [1.61 %, 5.70 %]`, čisté `7/240`, jasné `2/55`) → **FAIL** (předregistrovaný strop `≤ 2.5 %` / horní CI `≤ 5.0 %`).
  - *Forenzní analýza (striktně post-hoc, nemění selhání `v1`):* Všech **9/9** spuštěných hvězd mělo `ΔBIC_circ > 17.5` a **`ipd_gof_harmonic_amplitude ≥ 0.175`** (medián `0.400`, max `1.471` oproti mediánu `0.076` u nespouštěných): obsahovaly nerozlišené blízké blendy (`ipd_mp` až `17 %`), nahým okem viditelného konvektivního obra `κ Ser` (`G = 3.39`, M0.5IIIab) a galaktickou LPV (`BP-RP = 7.18`). Samotný řez `RUWE < 1.2` tedy v Gaia DR4 neodstraní harmonické IPD blendy.
- **Klauzule 4 (Slepý pozitivní test na známých NSS orbitách `P ∈ [10, 400 d]` — mimo v2 IPD obálku):** Detekováno **`21/21 = 100.0 %`**, přesná `< 5 %` obnova periody **`21/21 = 100.0 %`** → **PASS** (ověřuje vyhledávací jádro na silných NSS orbitách).
- **Klauzule 5 (300 empiricko-reziduálních Keplerových injekcí do reálných reziduí bez syntetického Gaussova šumu + reálný `van Maanen 2`):**
  - Čisté `10–400 d` (`SNR_eff ≥ 2.5`): síla **`78/79 = 98.7 %`**, přesná `< 5 %` obnova periody **`93.6 %`**.
  - Jasné `10–400 d` (`SNR_eff ≥ 2.5`): síla **`81/81 = 100.0 %`**, přesná `< 5 %` obnova periody **`95.1 %`**.
  - Souhrnně (`10–400 d`): síla **`159/160 = 99.4 %`** (`≥ 80 %`), přesná `< 5 %` obnova **`94.3 %`** (`≥ 90 %`) → **PASS**. (Dlouhé periody `400–1800 d` mimo rozsah: síla `62/62 = 100 %`, přesná `< 5 %` obnova `64.5 %`.)
  - Reálný 81-tranzitní `van Maanen 2` (`P = 6.24 d`): pozorované `ΔBIC_ecc(1.33×) = -12.66`; empiricko-reziduální injekce při `0.10 mas`: `96 %` (`e = 0`) a `90 %` (`e = 0.685`); při `0.15 mas`: `100 %` (`e = 0`) a `98 %` (`e = 0.685`).

### 2.2 Prospektivní konfirmační holdout `v2` ([30b_p4_v2_ipd_clean_confirmatory_holdout.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/30b_p4_v2_ipd_clean_confirmatory_holdout.py), [p4_v2_ipd_clean_confirmatory_holdout.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/results/p4_v2_ipd_clean_confirmatory_holdout.json))
Na základě forenzního zjištění z `v1` byla **předem předregistrována a v Gitu zamčena (`3fbdf2e`)** zpřesněná aplikační obálka `v2` (`5.0 ≤ G ≤ 16.0`, `RUWE < 1.20`, `ipd_gof_harmonic_amplitude < 0.15`, `ipd_frac_multi_peak ≤ 2`, `P ∈ [10, 400 d]`) a ověřena na **zcela novém 3. disjunktním vzorku** (`24` nových shardů napříč `12/12` base pixely, `0` překryv s `555` dřívějšími hvězdami):

- **Četnost kandidátních spuštění (ne-NSS hvězdy, `N = 302` = `237` čistých + `65` jasných):**
  - **Všechny periody (`ΔBIC_ecc > 10.0`):** **`2/302 = 0.66 %`** (`95% Wilson CI: [0.18 %, 2.38 %] ≤ 5.0 %`) → **PASS**!
    - Čisté (`G 11.0–16.0`): `2/237 = 0.84 %` (`[0.23 %, 3.02 %]`).
    - Jasné (`5.0 ≤ G < 8.5`, 11/12 pixelů): **`0/65 = 0.00 %`** (`[0.00 %, 5.58 %]` — horní mez > 5 % brání samostatnému tvrzení pro jasný stratum; platí pro sdruženou obálku).
  - **V operačním rozsahu `[10, 400 d]`:** **`1/302 = 0.33 %`** (`95% Wilson CI: [0.06 %, 1.85 %]`) → **PASS**! Jediný in-scope kandidát (`6520372340925079680`, `G = 13.28`, `ipd_ha = 0.031`, `ΔBIC_ecc = +139.5`, `P = 47.4 d`) zůstává **nepotvrzeným orbitálním kandidátem** a je konzervativně započítán jako FP.
- **Jediný blokující důvod ponechání `v2` v `PROVISIONAL` (jednomyslný audit):** Dodatečných `22/22` známých NSS orbit (celkem `43/43`, přesná `< 5 %` obnova `42/43 = 97.7 %`) má v `gaiadr4.gaia_source` hodnotu `ipd_gof_harmonic_amplitude = NULL`, takže `0/22` prošlo implementovaným filtrem `v2`. Pro povýšení na `QUALIFIED` v případné `v2.1` je třeba: (1) spustit empiricko-reziduální injekce přímo na `302` v2 hostitelských hvězdách, (2) pokrýt mezeru `G ∈ (8.5, 11.0)` a (3) předregistrovat pravidlo zacházení s `NULL` hodnotami IPD (např. dohledání v `gaiadr4.all_source_astrometry`).

![Gate P2-D v1 a prospektivní v2 konfirmační validace](/C:/Users/OFFICE3/.gemini/antigravity/brain/0ff9f9f4-542b-4c4a-8f61-02dd7f282100/fig_p4_1_gate_p2d_v1_and_v2_qualified.png)

---

## 3. Gate P1-C: Externí kalibrace jasného nulového bodu paralax (`Milliquas` + barevná citlivost mostu + `VLBI/HST`)

Skript [31_p4_gate_p1c_bright_zp_qualified.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/31_p4_gate_p1c_bright_zp_qualified.py) ([p4_gate_p1c_bright_zp_qualified.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/results/p4_gate_p1c_bright_zp_qualified.json)) a dodatečné auditní citlivostní testy ([p4_audit_sensitivity_verifications.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/results/p4_audit_sensitivity_verifications.json)) přinesly následující klíčová zjištění:

1. **Kvasarová kotva Milliquas (`VII/290/catalog`, `Type=='Q*'`, `z > 0.05`, `|μ|/σ_μ < 3`, `RUWE < 1.25`, 11/12 pixelů):** `N = 1 396`, vážený průměr **`-6.66 ± 3.08 μas`** (`χ²/dof = 0.966`), spojitý fit v uzlu mostu **`z_QSO(G = 18.43) = -6.38 ± 3.38 μas`** (`sklon = +0.63 ± 3.19 μas/mag`, `med BP-RP = 0.65`).
2. **Stabilita jasných širokých dvojhvězd a galaktické roviny:** 1D-`G` vážený posun `-3.48 ± 1.17 μas` a 2D-`(G, BP-RP)` vážený posun **`-2.83 ± 1.05 μas`** se shodují do `0.65 μas`; rozdíl galaktické roviny `|b| < 20°` (`N = 485`: `-3.18 ± 1.13 μas`) oproti vysokým šířkám `|b| ≥ 20°` (`N = 904`: `-1.12 ± 0.89 μas`) je nevýznamný (**`-2.07 ± 1.43 μas`**).
3. **Kandidátní modelově závislá barevná asociace na slabém mostu (`N = 1 926` párů):** Přechod mezi modrými kvasary (`BP-RP ≈ 0.65`) a červenými M-trpasličími sekundárními složkami (`BP-RP ≈ 2.5`) vykazuje výrazný sklon rozdílu paralax `Δπ_corr = π_mid(13.5) − π_faint(18.4)` s barvou sekundární složky:

| Specifikace regrese na slabém mostu (`p3_gate1_faint_bridge_dr4.parquet`) | `N` | Sklon `∂Δπ / ∂(BP-RP)₂` [μas/mag] | Nominální `z` |
|---|---:|---:|---:|
| Původní 2-regresorový WLS (`BP-RP₂`, `G₂`) | 1 926 | `+16.61 ± 5.16` | `3.22σ` |
| WLS s přidáním primárních členů (`G₁`, `BP-RP₁`) | 1 926 | `+13.93 ± 5.79` | `2.40σ` |
| Pouze jádrové barevné biny `1.5 ≤ BP-RP₂ < 3.2` (bez modrých WD a nejchladnějších M) | 1 775 | `+24.58 ± 7.75` | `3.17σ` |
| Robustní Huberova regrese (`δ = 1.345`, bootstrap SE) | 1 926 | `+17.48 ± 5.01` | `3.49σ` |

- V důsledku této nevalidované barevné asociace se lineárně extrapolovaný řetězec (**Chain A:** `zp_off = +41.12 ± 12.14 μas`, citlivostní ilustrace `H₀ = 80.52 ± 2.31`) a přímý neextrapolovaný řetězec (**Chain B:** `zp_off = +10.44 ± 8.80 μas`, ilustrace `H₀ = 75.58 ± 1.71`) liší o **`30.7 μas`** — ani jedna hodnota `H₀` proto není externě kvalifikovaným měřením.
4. **Externí VLBI/HST srovnání (`J/A+A/654/A20/table1`, `N = 46` čistých `G < 13`):** `DR4_corr − VLBI = -15.16 ± 51.03 μas` (`medián = -28.66 μas`, **`χ²/dof = 15.17`**; sekundární `Stassun+2016` EBs vrátily `0` shod). V souladu s auditem je tento test při rozptylu `±51 μas` a `χ²/dof = 15.2` **neinformativní** (nedokáže rozlišit `30.7 μas` rozpor řetězců A vs. B). Metoda **`gaia_dr4_bright_red_zp_chain_v1`** proto zůstává striktně **`PROVISIONAL`**.

![Gate P1-C Milliquas QSO, barevná citlivost mostu a VLBI/H0](/C:/Users/OFFICE3/.gemini/antigravity/brain/0ff9f9f4-542b-4c4a-8f61-02dd7f282100/fig_p4_2_gate_p1c_milliquas_chromatic_vlbi.png)

---

## 4. Finální uzávěrky Programu 3 (Miry) a Programu 4 (široké dvojhvězdy)

Skript [32_p4_mira_raw_epoch_controls_and_wb_symmetric.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/32_p4_mira_raw_epoch_controls_and_wb_symmetric.py) ([p4_closures_p3_likeforlike_and_p4_symmetric.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/results/p4_closures_p3_likeforlike_and_p4_symmetric.json)):

### 4.1 Program 3 (Miry — přesné raw-epoch kontroly bez RUWE řezu & gate diagnostika)
- **Přesný celkový M0 1D-AL RMS na skutečných DR4 epóchách (`include_aen = False`, bez jakéhokoli RUWE řezu, 11/12 pixelů):**
  - 18 Mir (`med G = 6.88`): medián celkového M0 RMS = **`0.683 mas`** (po M1 achromatickém fitu excess RMS = `0.605 mas`).
  - 61 nefiltrovaných jasných ne-Mir (`G ∈ [5.5, 9.0]`, `RUWE q50/q90 = 1.01/1.11`): medián celkového M0 RMS = **`0.0541 mas`**; v 1-k-1 `<G>`-párovaném srovnání (`N = 18`, `med |ΔG| = 0.46 mag`) je medián kontrol **`0.0532 mas`** → robustní poměr celkového M0 RMS činí **`12.83×`** (Wilcoxon `p = 7.90 × 10⁻⁴`, Mann-Whitney `p = 7.31 × 10⁻¹⁰`!).
  - *(Poznámka z auditu:* dřívější `42.8×` vycházelo z noise-subtracted excess estimátoru `0.605` vs. `0.014 mas`, kde se `27/61` kontrol ořezává na nulu, což činí poměr numericky nestabilním; smysluplným poměrem je **`12.83×`** v celkovém RMS. Kontrast `C_sky` mezi Mirami a kontrolami má `p = 0.222` a barvy Mir `BP-RP ∈ [5.43, 7.64]` přesahují kontroly `≤ 3.90`.)*
- **Gate diagnostika `G(t)` (`1 582` tranzitů Mir):** `1 338` tranzitů leží v `< 7.5` (`RMS(r₁) = 0.813 mas`), `198` v `7.5–8.8` (`0.570 mas`), pouze `43` v `8.8–10.0` (1 hvězda), `3` v `10.0–11.5` (1 hvězda) a `0` v `≥ 11.5`. Vnitrohvězdná korelace `Spearman(|r₁|, G(t))` je `-0.094` (`p = 0.099`) — **v souladu s auditem test pokrývá pouze přechod kolem `G ≈ 7.5` a nad `G ≈ 8.8` zůstává u tohoto jasného vzorku netestován.**

### 4.2 Program 4 (široké dvojhvězdy — symetrická neomezovaná izolace `G < 21`)
- **Symetrický audit `183` širokých (`5–30 kAU`) vs. `183` kontrolních (`0.25–1.5 kAU`) párů** s přesným fyzickým poloměrem `30 000 AU / d_pc` (zrušen dřívější strop `0.20°` — dotkl se `4` širokých a `10` kontrolních párů), dvěma kužely kolem **obou složek** (`ra_1,dec_1` i `ra_2,dec_2`) a striktní kontrolou 100% dokončení dotazů (`audit_ok = True` pro všech `366/366` párů):
  - Komovující 3. složky: široké **`4/183 (2.19 %)`** vs. kontroly **`1/183 (0.55 %)`** (Fisher `p = 0.186`); blízké `< 3"` optické objekty: `20/183 (10.93 %)` vs. `14/183 (7.65 %)`.
  - **Symetricky vyčištěný hlavní poměr (`162` širokých vs. `168` kontrolních):** před čištěním `1.218 ± 0.130` → **po symetrickém vyčištění `1.195 ± 0.122`** (`95% CI: [1.017, 1.479]`, těsně nad `1.0` na ~2σ). Procedurální defekt asymetrického čištění `W-1` je pro hlavní srovnání `183 vs. 183` uzavřen (asymetrický poměr vůči všem `963` nevyčištěným kontrolám neuvádíme jako hlavní výsledek); rozlišení **Newton+triply vs. QUMOND+EFE** zůstává poctivě **`INCONCLUSIVE`**.

![Uzávěrky P3 raw-epoch kontroly a P4 symetrická izolace G<21](/C:/Users/OFFICE3/.gemini/antigravity/brain/0ff9f9f4-542b-4c4a-8f61-02dd7f282100/fig_p4_3_p3_likeforlike_and_p4_symmetric.png)

---

## 5. Finální kryptografický zápis do DDRA ledgeru (Fáze 1–4 souhrn)

Ověřený stav sdíleného kryptografického ledgeru `D:\BlobMath\BlobMath_20261201\ledgers\ddra_method_feedback.jsonl` po Fázi 4 ([ddra_phase4_writeback_receipt.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/results/ddra_phase4_writeback_receipt.json)):
- **Nová hlava řetězce:** `seq = 103`, `entry_sha = 66f8f568ee977722acc69e170b78d9362c39f9e155e5e7a7d0f30f6e7c81d5a9`, `python -B -m ddra feedback verify` → **`passed: true`, `issues: []`**.
- **Přidané záznamy Fáze 4 (`seq 99–103`):**
  1. `seq 99`: Zpětná vazba na `gaia_dr4_aenfree_eccentric_epoch_search_v1` — dokumentace selhání Klauzule 3 (`9/295 = 3.05 %` bez IPD filtru), ponecháno `PROVISIONAL` / nahrazeno `v2`.
  2. `seq 100–101`: Registrace + zpětná vazba **`gaia_dr4_aenfree_eccentric_epoch_search_v2`** — striktně **`PROVISIONAL`** (prospektivní konfirmační trigger-rate gate `2/302 = 0.66 %` / `1/302 = 0.33 %` **PROŠEL**; povýšení na `QUALIFIED` podmíněno měřením pozitivní citlivosti uvnitř v2 IPD obálky a pokrytím `G ∈ (8.5, 11.0)`).
  3. `seq 102–103`: Registrace + zpětná vazba **`gaia_dr4_bright_red_zp_chain_v1`** — striktně **`PROVISIONAL`** (Milliquas `χ²/dof = 0.97`, ale `~31 μas` chromatická nejednoznačnost mostu a neinformativní VLBI `±51 μas`).
- **Dřívější trvale uzavřené slepé uličky z Fází 1–3 zůstávají v platnosti:** `DEAD-34..DEAD-37`, `DEAD-42`, `DEAD-45`, `DEAD-46`.
