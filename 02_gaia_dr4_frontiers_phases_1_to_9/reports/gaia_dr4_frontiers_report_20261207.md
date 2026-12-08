# Program Gaia DR4 Frontiers: 6 nových astrofyzikálních směrů (Post-Auditní Zpráva)

> [!IMPORTANT]
> **Epistemický standard a slepý duální audit:** Všech 6 směrů bylo vybudováno nad živými daty **Gaia DR4** (`ARI Heidelberg TAP`, `ESA CDN`, `VizieR`, `SIMBAD`, oficiální zdrojové tabulky `SH0ES arXiv:2012.08534` a `Napiwotzki+2020 SPY`) a následně podrobeno nezávislému slepému adversariálnímu auditu dvěma modely: **Claude Opus** (`--model opus --effort high`, [audit_claude_opus_frontiers.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/council/audit_claude_opus_frontiers.md)) a **OpenAI Codex** (`gpt-6.1-sol`, `high`, [audit_codex_gpt61_frontiers.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/council/audit_codex_gpt61_frontiers.md)). Veškeré chyby P0 a klíčové P1 z obou auditů byly empiricky opraveny ve skriptech [09_remediate_all_p0_p1_bugs.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/09_remediate_all_p0_p1_bugs.py), [09b_remediate_claude_unique.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/09b_remediate_claude_unique.py) a [09c_finish_test8_compact_control.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/09c_finish_test8_compact_control.py) a nadhodnocená tvrzení byla bez výjimky stažena.

---

## 0. Přehled výsledků a post-auditní mapa stavů

| Směr | Téma & rozsah dat | Finální post-auditní verdikt | Nejsilnější přeživší výsledek / objev | Stažené (retrakce) či zúžené tvrzení |
|---|---|---|---|---|
| **Track 1 & 2** | Schéma Gaia DR4 + 110-kontrolní epochový engine (`EpochAstrometryGoldenSample`) | **PROVISIONAL** (reprodukce AGIS ověřena; R2 mandát otevřen) | 100 5p hvězd: medián $\Delta\varpi = +0{,}10\,\mu\mathrm{as}$ (MAD $2{,}12\,\mu\mathrm{as}$), $\sigma_{\rm fit}/\sigma_{\rm cat} = 1{,}069$, nezávislý odd/even split-half (`N=25`): $\mathrm{std}(z) = 1{,}092$; oprava `np.deg2rad(scan_pos_angle)` (`dr4_lib.py` SHA-256 `bc3ec355...`) | Nepředstavuje nezávislou kalibraci chyb ani uzavření R2 orbitálního injection-recovery mandátu |
| **Track 3** | 25% oblohy: Široké dvojhvězdy (Newton vs. QUMOND+EFE) + Proxima Cen (`273 933` `<250 pc` RV hvězd) | **NEPRŮKAZNÉ** pro gravitaci (původní titulek **STAŽEN**) | Hrubý boost `+11,5 %` je silně hmotnostně závislý (`1,56×` pro $>1{,}75\,M_\odot$ vs. `0,97–1,11×` pro $<1{,}30\,M_\odot$); párování bez opakování `1,06–1,08` ($p > 0{,}053$); syntetické 30+30 mocky potvrzují nezkreslený Jakobián i nízkou rozlišovací sílu při `N=500`; Proxima Cen podmíněně vázaná (`0/20 000` nevázaných) | Stažen titulek *„vyřešení paradoxu Chae vs. Banik / Newton $3{,}04\sigma$“*; opravena chyba `rvs_var` (`-64,4 %`) a proměnného `N(m_scale)` v pravděpodobnosti |
| **Track 4A** | Gravitační rudé posuvy izolovaných bílých trpaslíků (`<10 pc`, NSD + SPY UVES) | **PROVISIONAL** (odhalena korupce v SIMBAD; zbytkový rozptyl zůstává) | Odhalena **korupce SIMBAD** na `van Maanen 2` (`+263 km/s`, $+36{,}6\sigma$ artefakt z `2006AstL...32..759G`); s přesnými chybami SPY `tableb1`: Všech 5 $\beta = 1{,}140 \pm 0{,}117$ ($\chi^2$-nafouknuto $\pm 0{,}202$, $p_{\rm GR}=0{,}0205$); LOO bez `Wolf 489`: $\beta = 1{,}088 \pm 0{,}117$ ($p_{\rm GR}=0{,}178$); kompletní účetnictví všech 19 WD `<10 pc` | Staženo *„napětí s OTR vyřešeno“*; *a priori* čistá nemagnetická DA podmnožina má jen `N=2` (`Wolf 489`, `LAWD 26`: $\beta = 2{,}10 \pm 0{,}60$, $p=0{,}020$) |
| **Track 4B** | Celooblohový cenzus WD exoplanet v `GaiaExoplanetCandidates` (`9 581` zdrojů → `16` WD + `1` G5 MS) | **PROVISIONAL** (forenzní veta platí; interpretace vlajkové lodi **STAŽENA**) | 17-řádkový forenzní registr (vč. `Stein 2051 B` a chybně zařazené G5 hvězdy `Kepler-1541`); `Gaia-ASOI-02222` (`16,36 pc`, $P=1895{,}6\,\mathrm{d}$, $e=0{,}690$) má `nss_masses` $m_2 \in [2{,}33\,M_{\rm Jup},\; 0{,}818\,M_\odot]$ a GF21 přejasnění $\Delta M_G = -0{,}261\,\mathrm{mag}$ | Staženo *„adiabatická post-AGB exoplaneta“* (před-AGB periastron $q_{\rm init} \approx 0{,}17\text{–}0{,}35\,\mathrm{AU}$ uvnitř obálky AGB!); buď dynamické doručení (rozptyl/Kozai), nebo nestejnosvítivá dvojice WD+WD; odstraněny kategorické nálepky *„AGB-forbidden“* |
| **Track 5A/B/C** | Temný radar (`ORBITAL_M1`), aliasy skenovacího zákona a paralakticky přesné mikročočkování (`N=264`) | **PROVISIONAL** (`5C` validováno na `LAWD 37` na `+0,2 d`; `DEAD-34` potvrzen) | **5A:** Oproti spárované normální `ORBITAL_M1` kontrole (`N=1 480`, `25,1 %`) mají temné dráhy `51,9 %` aliasů (Fisher $p = 2{,}80 \times 10^{-3}$; `6,6×` na `91,3 d`); 2 podmíněné M-trpasličí kandidáty (`m2 = 1,94` a `2,63 M☉`, bez surových epoch). **5C:** Oprava znaménka paralaxy dává **`LAWD 37` $t_{\rm CA} = 2019{,}8646$ vs. McGill+23 $2019{,}864$ ($\Delta t = +0{,}2\,\mathrm{d}$)**; top budoucí události: `Proxima Cen` (`2027.32`, `6,51 mas`), `LAWD 96` (`2032.10`, `3,85 mas`, Gaia-rozlišený!). | Staženy nálepky *„velký objev aliasů“*, *„spící NS / mass-gap“* (může jít o temnou vnitřní dvojici WD+WD!), *„vyloučení NS/BH v 5B“* i lineární predikce **`Luhman 16A` (`2034.22`)** kvůli 27,5-leté binární dráze AB (`~0,8"` reflex)! |
| **Track 6A/B/C** | Magneto-astrometrie, SH0ES 74/74 cefeidy ($H_0$) a konvekce Mir vs. kompaktní proměnné | **6A STAŽEN**; **6B KLÍČOVÝ KOSMOLOGICKÝ OBJEV**; **6C PROVISIONAL** po kontrolním testu | **6B:** Společný 3-parametrický fit `(M_W0, zp_off, sig_int)` odhalil **`2,7–3,6σ` zbytkový posun nulového bodu paralax jasných DR4 cefeid (`-12,1 ± 4,5` až `-15,7 ± 4,4 μas`) I PO ODEČTENÍ `tentative_parallax_bias`**, posouvající MW-reskalované $H_0$ na **`72,21 ± 0,76`** (Core65) / **`71,72 ± 0,75`** (All71) (neopravené DR4: `65,88 ± 0,66`). **6C:** Necenzurovaný 2MASS $K_s$ Tobit (`N=697`, sklon `1,13 ± 0,34`, `+3,37σ`) + **rozhodující kontrola `1 527` kompaktních proměnných (cefeidy + RR Lyrae)**: instrumentální efekt amplitudy je reálný ($\rho=+0{,}519, p=6{,}2\times 10^{-106}$), ale zastropovaný na **`0,069 mas`** (`0/380 > 0,3 mas`) vs. **`0,528 mas`** u Mir (`26/26 > 0,3 mas`, $p = 1{,}43 \times 10^{-17}$, `7,7×` výše!). | **6A:** nulová statistická síla (`N=56`). **6B:** stažena přesnost `±0,37` (fixní ZP). **6C:** stažena kolineární optická `BC_G` regrese, $d$-tautologický ICP test a nepřepočtené srovnání s 2D Chiavassa+18; zbývá otestovat extrémní barvy `BP-RP = 4–7` na surových epochách. |

---

## 1. Track 1 & 2: Infrastruktura Gaia DR4 a 110-kontrolní reprodukce epochové astrometrie

Přechodem na zrcadlo **ARI Heidelberg TAP** (`https://gaia.ari.uni-heidelberg.de/tap/sync`, odezva ~0,47 s, 58 tabulek `gaiadr4.*`) a implementací chunkovaného indexového dotazování `tap_in_chunks()` v [dr4_lib.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/dr4_lib.py) (`SHA-256: bc3ec355c48dc5a39fe3147ca4bd6f50b5dbbdea5559e391d741a1084a009ae4`) jsme odstranili úzká hrdla ESA TAP (HTTP 503) i chybu jednotek úhlu skenování (`psi_rad = np.deg2rad(scan_pos_angle)` bezpodmínečně pro všechny tranzity).

Klíčové ověřené metriky ([step2_epoch_engine_calibration.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/results/step2_epoch_engine_calibration.json), [step9b_claude_unique_remediation.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/results/step9b_claude_unique_remediation.json)):

- **Reprodukce 5p AGIS (`N = 100` Golden Sample hvězd):** medián $\Delta\varpi = +0{,}10\,\mu\mathrm{as}$, MAD $= 2{,}12\,\mu\mathrm{as}$, medián $\chi^2/\mathrm{dof} = 0{,}878$. Jak předpověděl audit Claude Opus (`+6 %`), empirický poměr formálních chyb činí $\sigma_{\rm fit}/\sigma_{\rm cat} = 1{,}069$ (IQR `[1,057; 1,089]`, max `1,483`).
- **Nezávislý split-half test (liché vs. sudé tranzity, `N = 25` 5p Golden hvězd):** medián $|z| = 0{,}977$ (ideál `0,674`), $\mathrm{std}(z) = 1{,}092$ (ideál `1,00`), podíl $|z| < 1 = 0{,}52$ (ideál `0,68`) — skutečné nezávislé nejistoty tranzitního enginu jsou tedy cca o `~9 %` širší než nominální odhad.
- **10 kontrol `JerkColour` (10p chromatický model):** korelace zrychlení $r(\alpha^*) = 0{,}99990$, $r(\delta) = 0{,}99987$.
- **Uzavření auditu (Codex P1-1..P1-3, Claude P0-2a/2b):** Metoda `gaia_dr4_kepler_closure_and_epoch_veto_v1` zůstává v DDRA ledgeru přísně **`PROVISIONAL`** (`DEVELOPMENT_REVIEW`). Povýšení na `QUALIFIED` vyžaduje (i) orbitální injection-recovery ($\ge 1\,000$ syntetických drah přes $P, e, a_0, G$), (ii) kalibraci chyb na kvasarech/hvězdokupách a (iii) uzavřený holdout nad `PAIR_M1`.

---

## 2. Track 3: Široké dvojhvězdy na 25 % oblohy (Newton vs. QUMOND+EFE) a Proxima Cen

Z `273 933` RV hvězd do `250 pc` v souvislém kvadrantu oblohy (HEALPix Base Pixels `0, 4, 8`, [fullsky_q25_dr4_d250_rv.parquet](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/data/fullsky_q25_dr4_d250_rv.parquet)) jsme izolovali `6 766` kandidátních dvojhvězd ([step3c_fullsky_wb_vetted_candidates.parquet](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/data/step3c_fullsky_wb_vetted_candidates.parquet)) a ověřili, že bezrozměrná rychlost $\tilde{v} = \Delta v_\perp / v_c$ je **100 % 2D projekcí v rovině oblohy** (medián rozdílu `0,000000`, Spearman $(|\Delta\mathrm{RV}|, \Delta v_\perp) = -0{,}013$).

![Track 3 — Široké dvojhvězdy (zmrazené selekce, párování a fixed-dataset pravděpodobnost)](C:/Users/OFFICE3/.gemini/antigravity/brain/0ff9f9f4-542b-4c4a-8f61-02dd7f282100/fig1_wide_binaries_mond_resolution.png)

### Empirické opravy P0 chyb (Codex P0-1/P0-2/P1-4 & Claude P0-3a/P0-3b)

1. **Příčina odmítnutí 64,4 % párů v prvním průchodu:** Nekalibrovaný DR4 řez `rv_chisq_pvalue < 0,01` odmítl `1 645 / 2 554` čistých dvojhvězd. Zmrazili jsme dvě explicitní spustitelné selekce (obě s DR4 `rv_gof < 3`, `~sb2`, `f_dl < 0,05`, `ruwe < 1,15`, `harm < 0,35`, `ipd < 2`, $\tilde{v}_{\rm cal} < 2{,}5$):
   - **`Sel_A`** (explicitně $e_{\Delta\mathrm{RV}} < 2{,}0\,\mathrm{km/s}$, `N = 1 099`, `ctrl = 520`, `wide = 210`);
   - **`Sel_B`** (bez horního řezu $e_{\Delta\mathrm{RV}}$, `N = 2 554`, `ctrl = 1 191`, `wide = 483`).
2. **Oprava proměnné velikosti vzorku v pravděpodobnosti + mock injection-recovery:** Původní podmínka `v_obs * sqrt(m_scale) < 2,5` uvnitř pravděpodobnostní funkce měnila počet datových bodů $N(m_{\rm scale})$. Zavedli jsme přesnou **fixed-dataset selekčně normalizovanou hustotu** s analytickým Jakobiánem $-\tfrac{1}{2}\ln m_{\rm scale} - \ln Z(2{,}5/\sqrt{m_{\rm scale}})$ a otestovali ji na `30` Newtonových a `30` MOND syntetických mocích (`N = 500`):
   - **30 Newtonových mocků** (pravé $m_{\rm scale} = 1{,}00$): medián $\Delta\ln\mathcal{L}(\mathrm{MOND}-\mathrm{N}) = -0{,}53$ (IQR `[-1,24; +0,79]`), $\hat{m}_{\rm scale} = 1{,}007$.
   - **30 MOND mocků** (`+19 %` boost): medián $\Delta\ln\mathcal{L}(\mathrm{MOND}-\mathrm{N}) = +1{,}33$ (IQR `[+0,88; +3,22]`), $\hat{m}_{\rm scale} = 1{,}047$.

| Selekce / Podvzorek | Hrubý poměr $\tilde{v}_{\rm wide}/\tilde{v}_{\rm ctrl}$ | Párování bez opakování | Rematch-Bootstrap (95% CI) | Fixed-Dataset $\Delta\ln\mathcal{L}(\mathrm{MOND}-\mathrm{N})$ |
|---|---:|---:|---:|---:|
| **`Sel_A` Vše** (`N=1 099`, `N_w=210`) | `1,113 ± 0,072` | `1,078` (`N=209`, MW $p=0{,}059$) | `1,198 ± 0,113` `[0,978; 1,411]` | `+2,88` |
| `Sel_A` Nízké hmotnosti `<1,30 M☉` (`N_w=51`) | `0,973 ± 0,158` | — | — | `-2,85` (`<1,35 M☉`, `N=348`) |
| `Sel_A` Vysoké hmotnosti `>1,75 M☉` (`N_w=24`) | **`1,556 ± 0,177`** | — | — | `+5,37` (`≥1,35 M☉`, `N=751`) |
| **`Sel_B` Vše** (`N=2 554`, `N_w=483`) | `1,115 ± 0,038` | `1,062` (`N=468`, MW $p=0{,}054$) | `1,054 ± 0,053` `[0,989; 1,203]` | `-3,37` |
| `Sel_B` Nízké hmotnosti `<1,30 M☉` (`N_w=235`) | `1,107 ± 0,058` | — | — | `-9,80` (`<1,35 M☉`, `N=1 585`) |
| `Sel_B` Vysoké hmotnosti `>1,75 M☉` (`N_w=24`) | **`1,556 ± 0,175`** | — | — | `+3,69` (`≥1,35 M☉`, `N=969`) |

> [!WARNING]
> **Post-auditní závěr pro Track 3:** Titulek *„vyřešení paradoxu Chae vs. Banik“* je **stažen**. Empiricky prokázaný a oběma auditory schválený výsledek zní: hrubý boost `+11,5 %` je **hmotnostně závislý a dominovaný skrytou trojnásobností/kontaminací** (`1,56×` v masivním binu), avšak současný 25% RV vzorek s $g_N/a_0 \approx 0{,}75\text{–}1{,}12$ je **mezi Newtonem a QUMOND+EFE neprůkazný** bez celooblohové izolace do $G < 21$, separačně závislé účinnosti veta trojhvězd, perspektivní korekce a plného fázového prostoru QUMOND+EFE (`DEAD-35`). **Proxima Cen** ($r_{\rm 3D} = 12\,838 \pm 137\,\mathrm{AU}$, $v_{\rm 3D}/v_{\rm esc} = 0{,}555\text{–}0{,}638$, `0/20 000` nevázaných losů → `95% UL < 1,5e-4`) je pouze podmíněnou kontrolou newtonovské vázanosti, nikoli diskriminátorem gravitace.

---

## 3. Track 4: Gravitační rudé posuvy izolovaných bílých trpaslíků a cenzus WD exoplanet

![Track 4 — Gravitační rudé posuvy izolovaných WD a forenzní cenzus 16 WD exoplanet](C:/Users/OFFICE3/.gemini/antigravity/brain/0ff9f9f4-542b-4c4a-8f61-02dd7f282100/fig2_wd_gravredshift_and_postagb_planets.png)

### 3.1 Track 4A: Odhalení korupce SIMBAD a úplný účet 19 bílých trpaslíků do 10 pc

Při srovnání astrometrické perspektivní radiální rychlosti $v_{\rm astrom}$ z Gaia DR4 (`NearestStarsDynamics`) se spektroskopií jsme odhalili **závažnou katalogovou korupci v SIMBAD** na **`van Maanen 2`**: hodnota `+263,0 km/s` (`2006AstL...32..759G`, Gontcharovova kompilace) představuje $+36{,}6\sigma$ artefakt (primární měření Ca II Greenstein 1972 / Gatewood & Russell 1974 udává $+39 \pm 4\,\mathrm{km/s}$, s explicitní výhradou možného tlakového posunu He v DZ atmosféře).

Načtením přesných nejistot z primární tabulky **Napiwotzki+2020 SPY VLT/UVES (`J/A+A/638/A131/tableb1`)** a zohledněním výhrad obou auditorů (křížová konzistence magnetického `DAP` typu u `LAWD 96`, známého DD kandidáta `CD-32 5613` a $\chi^2$-nafouknutých chyb $\beta$) dostáváme přesné výsledky ([step4a_definitive_isolated_wd_gr.parquet](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/data/step4a_definitive_isolated_wd_gr.parquet)):

| Podvzorek (`<10 pc` izolovaní WD) | $N$ | $\beta$ (surová SE) | $\chi^2$-nafouknutá SE | $\chi^2(\mathrm{GR}=1)/\mathrm{dof}$ ($p$) | Exaktní omnibus $Z_0$ |
|---|---:|---:|---:|---:|---:|
| **Všech 5** (4 SPY + `van Maanen 2` DZ) | 5 | `1,140 ± 0,117` | **`± 0,202`** | `13,33 / 5` (`p = 0,0205`) | `10,21σ` |
| **4 SPY** (bez DZ `van Maanen 2`) | 4 | `1,149 ± 0,293` | `± 0,587` | `12,07 / 4` (`p = 0,0168`) | `4,31σ` |
| **LOO bez `Wolf 489`** (nemodelový G&L fit `±8,6 km/s`) | 4 | **`1,088 ± 0,117`** | `± 0,165` | **`6,30 / 4` (`p = 0,1779`)** | `9,53σ` |
| ***A priori* čistí nemagnetičtí DA** (`Wolf 489`, `LAWD 26`) | 2 | `2,101 ± 0,452` | `± 0,600` | `7,83 / 2` (`p = 0,0199`) | `4,51σ` |

Kompletní účet všech **19 WD v `NearestStarsDynamics` (`<10 pc`)** odhalil, že po vyloučení `6` vícenásobných soustav (`Stein 2051 B`, `GJ 283 A`, `GJ 166 B`, `HD 100623 B`, `UCAC4 747-070768`, `Sirius B`), `4` hvězd s $\sigma(v_{\rm astrom}) > 35\,\mathrm{km/s}$ a `4` ne-DA typů (`van Maanen 2` DZ, `LAWD 37` DQ, `HL 4` DZ11, `EGGR 372` DQ9P, `EGGR 453` DZ13) je jediným dosud nezměřeným **čistým nemagnetickým DA** do 10 pc **`L 88-59` (`DA8.1`, $\sigma(v_{\rm astrom}) = 33{,}0\,\mathrm{km/s}$)**. Pro budoucí VLT/ESPRESSO kampaň je proto nutné cílit DA bílé trpaslíky v širším okruhu `10–25 pc` (nikoli DQ/DZ/DQP s tlakovými a Zeemanovými posuvy!).

### 3.2 Track 4B: Forenzní cenzus 16 bílých trpaslíků v `GaiaExoplanetCandidates`

Prohledáním **všech `9 581` unikátních zdrojů** v `GaiaExoplanetCandidates.parquet` přes přísnou polohu bílých trpaslíků v HR diagramu + `K1A0` + NSD jsme sestavili úplný 17-řádkový registr ([step4b_allsky_wd_exoplanets_reconciled_v2.parquet](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/data/step4b_allsky_wd_exoplanets_reconciled_v2.parquet): `16` skutečných bílých trpaslíků vč. `Stein 2051 B` + `1` chybně klasifikovaná hvězda hlavní posloupnosti G5V `Kepler-1541`):

- **Odhalené kontaminace a revize:**
  - `2` známé kompozitní dvojice bílých trpaslíků poblíž period skenování: **`PG 0945+246`** (`DA+DXP`, $P = 124{,}3\,\mathrm{d}$) a **`LP 939-74`** (`DA+DB`, $P = 60{,}8\,\mathrm{d}$).
  - `2` široké dvojhvězdy vyžadující kontrolu PSF/kontaminace: **`Stein 2051 B`** (`9,3"` k M4V složce A) a **`GALEX J0546`** (`3,92"`).
  - **`van Maanen 2`** ($P = 6{,}24\,\mathrm{d}, e = 0{,}685$): surové epochy (81 tranzitů) nepodporují keplerovskou dráhu oproti 6p perspektivnímu modelu ($\Delta\mathrm{BIC} = 9{,}9$ pro 6p; po auditu X-1 zmírněno na *„nepodpořeno surovými epochami“*).
  - **`L 88-59`** (`SPURIOUS`), **`BD+45 2247B`** a **`LP 579-33`** (`GOF > 8`), krátkoperiodičtí neadiabatičtí kandidáti **`VVV J1411`** (`10,6 d`) a **`EGGR 246`** (`2,04 d`) (odstraněna kategorická nálepka *„AGB-forbidden“* s ohledem na tranzitující planetu `WD 1856+534 b`).
- **Kritická post-auditní analýza vlajkového kandidáta `Gaia-ASOI-02222` (`Gaia DR4 1711005951573009792`, `16,36 pc`):**
  - Parametry NSS: $P = 1895{,}6\,\mathrm{d}$ (`0,94×` časové základny DR4), $e = 0{,}690$, $i = 89{,}84^\circ$, $a_0 = 0{,}667\,\mathrm{mas}$, $\mathrm{sig} = 8{,}42$, $\mathrm{GOF} = +0{,}43$, `5p RUWE = 1,010`.
  - **Zásah auditu Claude Opus (`P0-4B` — plně potvrzeno):** Současná poloosa $a_{\rm now} = 2{,}597\,\mathrm{AU}$ a $e = 0{,}690$ znamenají před-AGB periastron $q_{\rm init} = a_{\rm now}(M_{\rm WD}/M_{\rm prog})(1-e) = 0{,}174\text{–}0{,}348\,\mathrm{AU}$ pro $M_{\rm prog} = 1{,}5\text{–}3{,}0\,M_\odot$ — hluboko uvnitř obálky AGB obra! **Interpretace „adiabatické post-AGB exoplanety“ je stažena.**
  - **Test dvojice bílých trpaslíků (WD+WD):** Tabulka `nss_masses` explicitně povoluje $m_2 \in [0{,}00222;\; 0{,}818]\,M_\odot$ (`exo_proba = 0,781`), protože vyrušení fotocentra ve dvojici WD+WD může zmenšit $a_0$ na zdánlivých `2,87 M_Jup`. Naše porovnání s `52` jednotlivými GF21 bílými trpaslíky stejné barvy (`BP-RP = 0,497 ± 0,08`) dává **$M_G = 13{,}165$ vs. medián $13{,}427$ ($\Delta M_G = -0{,}261\,\mathrm{mag}$)** — vylučuje stejnosvítivý pár (`-0,75 mag`), ale odpovídá jak mírně lehčímu jednotlivému WD (`~0,55 M☉`) s dynamicky doručenou planetou (rozptyl / Kozai), tak **nestejnosvítivé dvojici WD+WD (poměr toků ~1:3)**! Kandidát vyžaduje UV/optickou spektroskopii a posterior ze surových epoch.

---

## 4. Track 5: Temný radar (`ORBITAL_M1`), aliasy skenování a paralakticky přesné mikročočkování

![Track 5 — Aliasy skenovacího zákona v temném ORBITAL_M1 vs. spárovaná kontrola a paralakticky přesná mapa mikročočkování](C:/Users/OFFICE3/.gemini/antigravity/brain/0ff9f9f4-542b-4c4a-8f61-02dd7f282100/fig3_dark_radar_aliases_and_microlensing.png)

### 4.1 Track 5A: Spárovaná kontrola aliasů skenovacího zákona a 2 podmíněné M-trpasličí kandidáty

- **Dekódování a připomenutí recallu:** `nss_masses.flag` (`NULL` čisté, `'G'` varování GOF); `11/11` detekce na způsobilých potvrzených Gaia BH; vyextrahováno `48` nových světelnostně kalibrovaných temných kandidátů ([step5d_new_true_dark_forensic.parquet](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/data/step5d_new_true_dark_forensic.parquet)).
- **Obohacení aliasů oproti spárované normální `ORBITAL_M1` kontrole (`Codex P1-13 & P2-1`, `Claude P1`):**
  - V pásmu $P \in [20, 200\,\mathrm{d}]$ padá do disjunktních 4 harmonik `[63; 91,3; 126; 182,6 d]` (`±5 %`) přesně **`14 / 27` (`51,9 %`; počty `[3, 7, 4, 0]`)** temných kandidátů oproti **`371 / 1 480` (`25,1 %`; `[45, 58, 128, 140]`)** ve spárované kontrole normálních hvězdných dvojhvězd (`m2 < 1,2 M☉`, `sig > 10`) — **přesný Fisherův test $p = 2{,}80 \times 10^{-3}$** (specificky na `91,3 d` je obohacení **`6,6×`**: `25,9 %` vs. `3,9 %`).
  - V rozšířené 7-harmonické sadě dle Claude Opus (`+31,5; 45,7; 121,75 d`) je poměr `14 / 27` (`51,9 %`) vs. `448 / 1 480` (`30,3 %`, **Fisher $p = 0{,}0165$**). Novost nad literaturou DR3 nenárokujeme; pravidlo ukládáme čistě jako konzervativní předregistrované veto.
- **2 podmíněné M-trpasličí kandidáty s nulovým tokovým poměrem ($f_{\max} = 1{,}0$, 0 sousedů do `10"`, `ipd_mp = 0`, `TUWE < 1,0`, `GOF ≤ 0`, přežívají `+2σ` test paralaxy):**
  1. **`Gaia DR4 2820326936759269760`** (`467 pc`, M3V `Teff = 3407 K`, `G = 18,76`, $P = 1047{,}6 \pm 9{,}0\,\mathrm{d}$, $e = 0{,}501$, $a_0 = 5{,}04\,\mathrm{mas}$, $m_1 = 0{,}29$, **$m_2 = 1{,}94\,[1{,}53\text{–}2{,}51]\,M_\odot$**, `5p RUWE = 1,56 → TUWE = 0,995`, `449` dobrých AL pozorování).
  2. **`Gaia DR4 3529448096281322368`** (`854 pc`, M0V `Teff = 3788 K`, `G = 18,11`, $P = 677{,}7 \pm 5{,}8\,\mathrm{d}$, $e = 0{,}384$, $a_0 = 2{,}27\,\mathrm{mas}$, $m_1 = 0{,}46$, **$m_2 = 2{,}63\,[2{,}08\text{–}3{,}40]\,M_\odot$**, `5p RUWE = 1,31 → TUWE = 0,887`, `560` dobrých AL pozorování).
  - **Povinné post-auditní výhrady (Codex P1-12, Claude P1):** Staženy nálepky *„spící NS / lower-mass-gap“* — test dvojčete hlavní posloupnosti **nevylučuje temnou vnitřní dvojici bílých trpaslíků** (např. `1,0 + 0,94 M☉` je opticky neviditelná!); oba objekty chybí v dostupných shardečkách `EpochAstrometry` a mají `largest_gap_in_phase = NaN`, takže vyžadují potvrzení fázového pokrytí a optickou/NIR RV spektroskopii (očekávaná poloamplituda $K_1 \sim \text{desítky km/s}$).

### 4.2 Track 5B & 5C: Paralakticky přesné mikročočkování validované na `LAWD 37` ($\Delta t = +0{,}2\,\mathrm{d}$)

- **Rekonciliace 5B vs. 6A:** V `step5b` (`accel_tan_snr > 3`) je `19` jednotlivých hvězd (`multiplicity == 1`, maximum je známý hostitel planety `GJ 3512` s $m_{2,\min}(10\,\mathrm{AU}) \approx 9{,}0\,M_{\rm Jup}$), zatímco `62` hvězd v 6A odpovídá volnějšímu prahu (`accel_tan_snr > 2,5 OR hg_pma_snr > 3`). Staženo tvrzení o vyloučení NS/BH (dolní meze neposkytují horní meze bez injection-recovery).
- **Oprava znaménka paralaxy a nezávislá ground-truth validace (`Codex P0-3..P0-5`, `Claude P0-5C-a/b`):** Po opravě znaménka roční paralaxy (`dpx = +p_as*(Xe*sin(a) - Ye*cos(a))`), odstranění umělé dolní meze hmotnosti `0,05 M☉`, oddělení posunu hlavního obrazu $\delta_+$ od posunu fotocentra $\delta_{\rm cent}$ (vč. neodděleného zředění světlem čočky $f_S = F_S/(F_S+F_L)$) a propagaci plné chyby $\sigma(b_{\min})$ dostáváme katalog **`264` blízkých průchodů ($b_{\rm lin} \le 5''$)** ([step5c_microlensing_remediated_v2.parquet](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/data/step5c_microlensing_remediated_v2.parquet): `65` DR4, `63` DR5, `136` budoucích 2025–2035):
  - **Validace na McGill+2023 `LAWD 37` (`5332606350796955904`):** predikce **$t_{\rm CA} = 2019{,}8646$** vs. pozorováno **$2019{,}864$ ($\Delta t = +0{,}2\,\mathrm{dne}$!)**, $b_{\min} = 0{,}396''$ vs. $0{,}380''$, $\delta_{\rm cent} = 2{,}31\,\mathrm{mas}$!
  - **Retroaktivní mrtvá ulička (`DEAD-34`):** Katalogové `bg_aen` u retroaktivních událostí převyšuje predikované čočkování mediánově **`8,9×`** (halo čočky + crowding) — katalogové `RUWE/AEN` nelze použít k přímé detekci retroaktivního čočkování.

| Čočka | $t_{\rm CA}$ | $b_{\min}$ [$''$] | $\sigma(b_{\min})$ [mas] | $\Delta G$ | Rozlišený $\delta_{\rm cent}$ [mas] | Nerozlišený blend [mas] | Režim rozlišení & post-auditní stav |
|---|---:|---:|---:|---:|---:|---:|---|
| **Proxima Cen** | `2027,316` | `0,1024` | `1,17` | `10,93` | **`6,512`** | `0,0003` | `HST/JWST_RES` (**OK** — nutná rozlišená astrometrie!) |
| **L 205-128** | `2029,547` | `0,0846` | `6,13` | `11,08` | **`4,043`** | `0,0001` | `HST/JWST_RES` (**OK**) |
| **LAWD 96** (DAP WD) | `2032,096` | `0,1977` | `12,04` | `8,06` | **`3,849`** | `0,0023` | **`GAIA_RES (>0,15")`** (**OK** — prioritní WD hmotnost!) |
| **L 347-14** | `2033,311` | `0,0776` | **`0,63`** | `7,23` | **`2,940`** | `0,0038` | `HST/JWST_RES` (**OK** — sub-mas přesnost dráhy!) |
| **V1352 Ori** | `2025,542` | `0,1032` | `2,47` | `10,34` | `2,865` | `0,0002` | `HST/JWST_RES` (**OK**) |
| **vB 10** (M8V) | `2026,502` | `0,1112` | `1,02` | `5,08` | `1,310` | `0,0121` | `HST/JWST_RES` (**OK** — časná epocha 2026!) |
| ~~Luhman 16A~~ | `2034,223` | `0,0603` | `26,77` | `1,43` | `2,104` | `0,4445` | **STAŽENO (P0-5C-b):** 27,5-letá binární dráha AB má `~0,8"` reflex! |
| *41 Ara A / 70 Oph B* | `2034 / 2027` | `0,45 / 0,74` | `99 / 51` | `15 / 12` | `1,69 / 1,45` | `0,0000` | **VAROVÁNÍ `2P_BG_NO_PM`** (pozadí nemá vlastní pohyb!) |

---

## 5. Track 6: Magneto-astrometrie, SH0ES 74/74 cefeidy ($H_0$) a konvekce Mir

![Track 6 — SH0ES 74/74 cefeidy v Gaia DR4 (společný ZP+sigma_int fit) a konvekční disperze Mir vs. 380 kompaktních proměnných](C:/Users/OFFICE3/.gemini/antigravity/brain/0ff9f9f4-542b-4c4a-8f61-02dd7f282100/fig4_shoes_h0_and_mira_convection.png)

### 5.1 Track 6A: Magneto-astrometrie `<10 pc` (staženo jako kauzální vyloučení)
Na `N = 56` jednotlivých `<10 pc` hvězdách s rotací z DR4 je korelace $\rho(\mathrm{activity\_index\_G}, \mathrm{jitter}) = +0{,}101$ (`95% CI [-0,17; +0,35]`). Jak správně zdůraznili oba auditoři (`Codex P0-8`, `Claude P1`), skvrnový posun fotocentra ($\lesssim \text{několik }\mu\mathrm{as}$) leží hluboko pod šumem jednotlivých tranzitů Gaia — test nemá fyzikální rozlišovací sílu (`DEAD-37`).

### 5.2 Track 6B: SH0ES 74/74 MW cefeidy v Gaia DR4 — Objev `2,7–3,6σ` zbytkového ZP jasných hvězd

Napárovali jsme **všech `74 / 74` oficiálních MW cefeid** z Riess+2021 (`arXiv:2012.08534`, `bigtable_redux3.tex`, vč. všech 4 zdrojů `NssAccelerationAstro` z ESA CDN; ověřeno, že `AW Per` v tabulce SH0ES 74 není), opravili parser `$^*$$^*$` (vyloučeny `S Vul`, `SV Vul`), explicitně vyřadili `RW Cam` (chybějící `tentative_parallax_bias`) a doplnili člen $+\ln\sigma^2$ do ABL log-věrohodnosti ([step6b_shoes74_remediated_v2.parquet](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/data/step6b_shoes74_remediated_v2.parquet)). Znaménko `plx_dr4 - tentative_parallax_bias` bylo nezávisle ověřeno na `500` DR4 kvasarech (`-59,8 → -8,9 μas`).

**Klíčový výsledek vyvolaný auditem Claude Opus (`P0-6B`):** Po uvolnění zbytkového nulového bodu `zp_off` a vnitřního rozptylu `sig_int` současně s $M_{W,0}$ se objevil **statisticky významný (`2,7–3,6σ`) zbytkový posun paralax jasných cefeid I PO aplikaci oficiální korekce `tentative_parallax_bias`** (téměř totožný co do velikosti i znaménka se slavným `-14 ± 6 μas` z EDR3 v Riess+2021, a opačného znaménka než u slabých modrých kvasarů!):

| Model / Vzorek (`SH0ES MW cefeidy`) | $N$ | $M_{W,0}$ [mag] | Zbytkový `zp_off` [$\mu\mathrm{as}$] | $\sigma_{\rm int}$ [mag] | $\chi^2/\mathrm{dof}$ | MW-reskalované $H_0$ [km s$^{-1}$ Mpc$^{-1}$] |
|---|---:|---:|---:|---:|---:|---:|
| EDR3 `-14 μas` (Riess+21 Core, fixní ZP) | 65 | `-5,9177 ± 0,0136` | fixní `-14` | fixní `0,070` | `0,93` | `73,65 ± 0,46` |
| **Gaia DR4 Raw NEOPRAVENÉ (`-58,8 μas` bias!)** | 65 | `-6,1601 ± 0,0217` | `0` (chyba!) | fixní `0,070` | `4,07` | **`65,88 ± 0,66`** (`-10,9 %` past!) |
| DR4 Final `- tent_bias` (Core, fixní `zp_off=0`) | 65 | `-5,9086 ± 0,0133` | fixní `0` | fixní `0,070` | `1,55` | `73,96 ± 0,45` (vs. 5p `73,89`, posun `+0,10 %`) |
| DR4 Clean Single vs. Flagged Binary (fixní ZP) | `39 / 32` | `-5,896 / -5,923` | fixní `0` | fixní `0,070` | `1,67 / 1,73` | `74,39 ± 0,61` vs. `73,48 ± 0,71` |
| **DR4 Joint FREE `(M_W0, zp_off, sig_int)` Core65** | **65** | **`-5,9608 ± 0,0229`** | **`-12,1 ± 4,5` (`2,7σ`!)** | **`0,079 ± 0,012`** | — | **`72,21 ± 0,76`** |
| **DR4 Joint FREE `(M_W0, zp_off, sig_int)` All71** | **71** | **`-5,9755 ± 0,0227`** | **`-15,7 ± 4,4` (`3,6σ`!)** | **`0,081 ± 0,013`** | — | **`71,72 ± 0,75`** |
| DR4 Prior `zp ~ N(0, 10 μas)`, FREE `sig_int` Core65 | 65 | `-5,9519 ± 0,0215` | `-10,0 ± 4,1` | `0,079 ± 0,012` | — | `72,51 ± 0,72` |

> [!NOTE]
> Uvedené hodnoty $H_0$ představují **MW-kotevní reskalování** $73{,}24 \times 10^{0{,}2(M_{W,0}+5{,}93)}$ při fixních ostatních stupních žebříku SH0ES (`DEAD-36`). I po plném uvolnění jasného nulového bodu zůstává MW-reskalované $H_0 \approx 71{,}7\text{–}72{,}5 \pm 0{,}75$ o `~4,5–5σ` nad Planckem (`67,4 ± 0,5`).

### 5.3 Track 6C: Konvekční disperze Mir vs. rozhodující kontrola `1 527` kompaktních proměnných

Původní optickou `BC_G` regresi, $d$-tautologický `H_p` ICP test a nepřepočtené srovnání s 2D Chiavassa+18 jsme na základě auditů **plně stáhli** (`DEAD-37`). Nahradili jsme je:
1. **Necenzurovaným 2MASS $K_s$ vzorkem `N = 700`** ([step6c_untruncated_2mass_remediated_v2.parquet](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/data/step6c_untruncated_2mass_remediated_v2.parquet), zachováno všech `346` cenzurovaných hvězd s `AEN ≤ 0,03 mas`): **cenzurovaný Tobit MLE** při kontrole `(G, BP-RP)` dává **`slope(theta_R_2MASS) = 1,131 ± 0,335` (`t = +3,37σ`)**; `P(AEN > 0,1 mas) = 37,4 %` pro $\theta_{R,K} > 2\,\mathrm{mas}$ vs. `7,1 %` pro $\le 1\,\mathrm{mas}$.
2. **Rozhodujícím falzifikačním testem navrženým Claude Opus (`P0-6C-b`):** Stáhli jsme **`1 527` jasných jednotlivých kompaktních proměnných hvězd** (cefeidy + RR Lyrae, $\theta_R \ll 0{,}05\,\mathrm{mas}$, `RUWE < 1,4`, `ipd_mp = 0`, [step9c_compact_variable_controls.parquet](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/data/step9c_compact_variable_controls.parquet)) s přesně změřenou amplitudou `peak_to_peak_g` a barevnou exkurzí $|\Delta BP - \Delta RP|$:

| Skupina (jednotlivé, `RUWE < 1,4`, `ipd_mp = 0`) | $N$ | Med $G$ | Med amplituda | Med `AEN_5p` [mas] (IQR) | Podíl `> 0,1 mas` | Podíl `> 0,3 mas` |
|---|---:|---:|---:|---:|---:|---:|
| **Kompaktní vše (`p2p_G > 1,0 mag`)** | 380 | `12,96` | `1,09` (p2p) | **`0,0690`** `[0,059; 0,078]` | `2,1 %` | **`0,0 %` (`0/380`)** |
| → Kompaktní cefeidy (`p2p_G > 1,0 mag`) | 87 | `12,75` | `1,09` (p2p) | `0,0693` `[0,058; 0,083]` | `5,7 %` | **`0,0 %`** |
| → Kompaktní RR Lyrae (`p2p_G > 1,0 mag`) | 293 | `13,01` | `1,09` (p2p) | `0,0690` `[0,060; 0,077]` | `1,0 %` | **`0,0 %`** |
| Kompaktní extrémní barva (`|ΔBP-ΔRP| > 0,45`) | 243 | `12,84` | `1,09` (ce `0,49`) | **`0,0704`** `[0,059; 0,080]` | `2,9 %` | **`0,0 %`** |
| Kompaktní jasný gate-režim (`G ∈ [7; 10,5]`) | 49 | — | `>0,8` | **`0,0565`** (q75 `0,072`) | — | **`0,0 %`** |
| Kompaktní 1-na-1 spárované v $G$ s Mirami | 26 | `6,78` | `1,13` (ce `0,54`) | **`0,0855`** | — | `0,0 %` |
| **Změřené SRV (`0 < amp ≤ 0,5`)** | 242 | `5,88` | `0,09` (semi) | `0,0352` `[0,000; 0,098]` | `24,8 %` | `7,9 %` |
| **Změřené Miry (`amp > 1,0`, $\theta_R \sim 3\,\mathrm{mas}$)** | **26** | **`7,14`** | `1,18` (semi) | **`0,5281`** `[0,370; 0,803]` | **`100,0 %`** | **`100,0 %` (`26/26`)** |

**Dvousečný, čistý vědecký výsledek:**
1. Uvnitř `1 527` kompaktních proměnných **skutečně existuje** silná instrumentální závislost `AEN_5p` na amplitudě ($\rho = +0{,}519$, $p = 6{,}2 \times 10^{-106}$) i barevné exkurzi ($\rho = +0{,}468$, $p = 5{,}5 \times 10^{-84}$) — přesně jak varoval Claude Opus!
2. **Tento instrumentální efekt je však tvrdě zastropován na `0,06–0,09 mas` (`0 / 380 > 0,3 mas`)** — a to i v jasném gate-switching režimu (`G ∈ [6; 10,5]`), zatímco **100 % (`26 / 26`) Mir leží na `0,37–0,80 mas` (`medián 0,528 mas`, `7,7×` výše, MW $p = 1{,}43 \times 10^{-17}$; $G$-párovaný Wilcoxon $p = 2{,}98 \times 10^{-8}$; jasný box `G ∈ [6; 9,5]`: `0,431` vs. `0,066 mas`, $p = 5{,}31 \times 10^{-6}$)!**
3. **Zůstávající limit (`PROVISIONAL`):** Kompaktní cefeidy/RR Lyrae nedosahují extrémních molekulárních barev Mir (`BP-RP = 4–7`, pásy TiO/VO) ani `2–4 mag` optických zdvihů; definitivní oddělení povrchové konvekce od extrémně červené chromatiky vyžaduje modelování surových tranzitních reziduí v závislosti na okamžité barvě.

---

## 6. Kryptografický zápis do DDRA ledgeru & ověření hash řetězce

Všechny audity (doslovně Claude Opus + OpenAI Codex) a kompletní log empirických oprav P0/P1 byly zmrazeny do neměnného balíku [FRONTIERS_DUAL_AUDIT_BUNDLE_20261207.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/council/FRONTIERS_DUAL_AUDIT_BUNDLE_20261207.md) (`70 918 B`, `SHA-256: fe5853bd004a4ae82f948e40242087fe81010bb8844c44f142bc8ee9a1deed59`) a kryptograficky zapsány do [ddra_method_feedback.jsonl](file:///D:/BlobMath/BlobMath_20261201/ledgers/ddra_method_feedback.jsonl) (potvrzení: [ddra_frontiers_writeback_receipt.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/results/ddra_frontiers_writeback_receipt.json)):

- **Rozšíření řetězce:** `seq 57 → seq 64` (nová hlava `296cab446909a1b5fc00019d0fb948790a8d1410fd1281d824f35b478cad9668`, `python -B -m ddra feedback verify` → **`passed: true, entries: 64, issues: []`**).
- **Metody (přísně `PROVISIONAL / DEVELOPMENT_REVIEW`, bez předčasného povýšení fyzikálních tvrzení):**
  - `seq 58`: Aktualizace `gaia_dr4_kepler_closure_and_epoch_veto_v1` (110-kontrolní AGIS reprodukce + erratum `dr4_lib.py` + odd/even split-half).
  - `seq 59–60`: Registrace `gaia_dr4_parallax_bias_and_alias_veto_v1` (ověření znaménka `tentative_parallax_bias`, společný jasný ZP fit SH0ES, spárované veto aliasů skenování).
- **4 nové auditor-ověřené mrtvé uličky (`DEAD-34` až `DEAD-37`):**
  - **`DEAD-34` (`seq 61`):** Katalogové `RUWE/AEN` jako přímá detekce retroaktivního mikročočkování (halo čočky převyšuje signál `8,9×`).
  - **`DEAD-35` (`seq 62`):** Neseparovaný celkový poměr $\tilde{v}$ a pravděpodobnost s proměnným ořezem $N(m_{\rm scale})$ v testech širokých dvojhvězd.
  - **`DEAD-36` (`seq 63`):** Neopravené DR4 paralaxy (`-10,9 %` bias) nebo fixní `zp_off = 0` v ABL fitech cefeid pro $H_0$.
  - **`DEAD-37` (`seq 64`):** Katalogová korelace aktivity a astrometrického jitteru `<10 pc` a oříznutá optická `BC_G` regrese / `H_p` ICP pro konvekci Mir.

---

## 7. Přehled klíčových souborů a reprodukovatelnosti

- **Pracovní adresář projektu:** [gaia_dr4_frontiers_20261207](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207)
- **Jádrová knihovna:** [dr4_lib.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/dr4_lib.py) (`SHA-256: bc3ec355c48dc5a3...`)
- **Post-auditní remediační skripty & výsledky:** [09_remediate_all_p0_p1_bugs.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/09_remediate_all_p0_p1_bugs.py), [09b_remediate_claude_unique.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/09b_remediate_claude_unique.py), [09c_finish_test8_compact_control.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/09c_finish_test8_compact_control.py), [step9_codex_p0_p1_remediation.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/results/step9_codex_p0_p1_remediation.json), [step9b_claude_unique_remediation.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/results/step9b_claude_unique_remediation.json)
- **Neměnný duální audit & DDRA potvrzení:** [FRONTIERS_DUAL_AUDIT_BUNDLE_20261207.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/council/FRONTIERS_DUAL_AUDIT_BUNDLE_20261207.md), [ddra_frontiers_writeback_receipt.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/results/ddra_frontiers_writeback_receipt.json)
