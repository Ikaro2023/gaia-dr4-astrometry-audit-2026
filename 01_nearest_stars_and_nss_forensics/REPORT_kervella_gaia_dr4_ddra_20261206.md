# Gaia DR4 × DDRA: Hloubková forenzní analýza, přelomové objevy, slepý audit (Claude Opus + Codex gpt-6.1-sol) a návrh pro prof. Pierra Kervella

> [!IMPORTANT]
> **Kryptografický stav DDRA:** Kompletní výzkum prošel dvoustupňovým nezávislým křížovým auditem (**Claude Opus `high`** + **OpenAI Codex `gpt-6.1-sol high`**), následnou empirickou nápravou všech P0/P1 nálezů a zápisem do hash-chainovaného DDRA ledgeru ([ddra_method_feedback.jsonl](file:///D:/BlobMath/BlobMath_20261201/ledgers/ddra_method_feedback.jsonl), záznamy `seq 37–42`, `passed: true`, `entries: 42`, `chain_head`: `30036fe4d5fb0c58e60e47592ecca248bc4c98c98bcb94c15110506e7eafda8b`).

---

## 1. Co zůstalo skálopevné po nekompromisním Round-2 auditu (Top 4 ověřené výsledky)

Oba slepí auditoři (Claude Opus `22 KB` a Codex `36 KB`) rozebrali každou rovnici, p-hodnotu i kauzální tvrzení na atomy. Následující objevy **přežily plný adversariální audit i dodatečné empirické kill-testy** a představují reálný, publikovatelný přínos pro Gaia DR4 a tým prof. Kervella:

### 1.1. Systémové porušení dvoutělesové geometrie centrální síly a Keplerovy uzávěry v Gaia DR4 `NssMasses` (`PAIR_M1`)
* **Problém:** Tabulka `NssMasses` (metoda `PAIR_M1`) odvozuje hmotnost sekundární složky u rozlišených dvojhvězd poměrem zrychlení $m_2 = m_1 |\mathbf{a}_1| / |\mathbf{a}_2|$, čímž generuje 68 kandidátů s $m_2 > 3\,M_\odot$ (až $13.5\,M_\odot$, v 52/68 s `flag = 'G'`).
* **Modelově nezávislý, necirkulární geometrický důkaz (doplněno dle Claude `P1-13`):** V jakémkoli dvoutělesovém newtonovském systému (vázaném i nevázaném) musí vektor zrychlení primární složky mířit přímo na sekundární složku (`radius_vector_acceleration_angle = 0°`) a obě zrychlení musí být antiparalelní (`accelerations_angle = 180°`). Tato geometrie nezávisí na hmotnosti ani paralaxe:
  * **Kontrola ($m_2 < 1.5\,M_\odot$, $N = 60$):** medián `radius_vector_acceleration_angle` = **`2.81°`** (pouze `5.0 %` nad `30°`), medián `accelerations_angle` = **`174.83°`**.
  * **Těžké `PAIR_M1` ($m_2 > 3.0\,M_\odot$, $N = 68$):** medián `radius_vector_acceleration_angle` = **`51.71°`** (**`69.1 %` nad `30°`**, Mann–Whitney $p = 8.71 \times 10^{-15}$), medián `accelerations_angle` = **`154.89°`** ($p = 2.05 \times 10^{-12}$).
* **Keplerova uzávěra $\Gamma_K \le 1$ s přesným $1/\varpi^3$ Monte Carlo šířením chyb:**
  $$\Gamma_K = \frac{|\mathbf{a}_1 - \mathbf{a}_2|\,s_{\rm AU}^2}{G_{\rm AU}(m_1 + m_2)} = \frac{a_{\rm diff}\,\theta^2}{G_{\rm AU}(m_1 + m_2)\,\varpi^3} \le 1$$
  * Numericky jsme ověřili, že náš čitatel $M_{\rm tot,\min}$ je na 6 desetinných míst identický (`median = 1.000000`, IQR `[1.000000, 1.000000]`) se sloupcem `total_mass_from_separation_au` přímo v oficiální tabulce `NssResolvedPair` (kde je u těžkých párů medián **`1,609 M_☉`** a maximum **`82,538 M_☉`**, zatímco u kontrol `0.69 M_☉`!).
  * Společné 5 000-tahové Monte Carlo s přesnou kubickou vazbou $\varpi^{-3}$ dává **`59 / 68 (86.8 %)`** jednostranných $3\sigma$ porušení — a dokonce i při **dvojnásobném nafouknutí všech nejistot (`×2.0`, dle Claude `P1-14`)** zůstává **`58 / 68 (85.3 %)`** porušených (vs. `3 / 60 = 5.0 %` u kontrol).
* **Kompletní inventář všech 10 nepřísně porušených párů ($68 - 58 = 10$, dle Codex `M7`):**
  * Vlajková loď `484349582303865088` ($m_2 = 7.16\,M_\odot$, $\Gamma_K = 0.82$) je známý hierarchický trojhvězdný systém **`BD+67 381` (`MSC 05249+6740`, $N_c = 3$)** s rentgenovým zdrojem ROSAT. Na nezávislých transitních průměrech raw dat `EpochAstrometryGoldenSample` (123 transitů) se poziční úhel zrychlení primární složky otočil mezi první a druhou polovinou mise o **`-50.2° ± 7.7°` (`6.5σ`)**, ze `349.9° ± 2.0°` na `299.7° ± 7.4°`!
  * `4322958461161693184` (`HIP 96037` / `WDS STF 2536`, sledováno od 1829) a `428885852117226752` (`HIP 1846` / `WDS HDS 52`) jsou klasické vizuální dvojhvězdy s dlouhodobým WDS obloukem.
  * Zbývajících **7 párů** (včetně 10. objektu `1550495567656818560`, $\Gamma_K = 2.054$, `sep = 0.269"`, `ipd_mp = 57 %`, `blend = 26 %`) leží na extrémně těsných separacích `0.21"–0.30"` s `ipd_frac_multi_peak = 35–60 %` a vysokým blendováním.
  * *Korektní hranice tvrzení (po auditu):* Z `PAIR_M1` nelze doložit populaci čistých černých děr (a katalog by měl před výpočtem `m2` kontrolovat `Gamma_K <= 1` a úhel vektoru zrychlení), což ovšem nevylučuje skrytý kompaktní objekt uvnitř hierarchického trojhvězdného systému.

### 1.2. Konkrétní, okamžitě reprodukovatelné položky pro corrigendum `NearestStarsDynamics` prof. Kervella
Všechny ověřené položky jsou exportovány v připraveném CSV [kervella_nsd_corrigendum_items.csv](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/kervella_gaia_dr4_ddra_20261206/results/kervella_nsd_corrigendum_items.csv):
1. **Konvence chybějící `rv_spect = NaN` u bílých trpaslíků (`model_type = 'acc'`):** Všech 11 objektů s `rv_spect = NaN` a `accel_tan_snr > 2` (včetně `Wolf 489`, `LAWD 37`, `CD-32 5613`, `HL 4`, `van Maanen's Star`, `LAWD 26`, `SIPS J1259-4336`, `EGGR 290`, `EGGR 41`) má `cos(persp_accel, pm) = 0.00000` (odečten jen sférický člen $\perp \boldsymbol{\mu}$, radiální člen s $v_r = 0$) a jejich `accel_tan` je kolineární s vlastním pohybem (`|cos| = 0.85–1.00`). Prof. Kervellovi je vhodné položit jako konkrétní dotaz, zda jde o záměrnou konvenci pro odvození `rv_astrom`, a doporučit explicitní flag v corrigendu, aby si uživatelé tyto hodnoty nepletli s oběžným zrychlením průvodce.
2. **Negativní sentinel chyby u `EV Lac` (`1934263333784036736`):** V řádku `model_type = 'lin'` je `rv_astrom_error = -0.0010 km/s`.
3. **Extrémní `accel_spect` v DACE:**
   * **`Tabit` (`3288921720025503360`):** `accel_spect = +826.64 ± 39.80 m/s/yr` vs. `acc accel_tan = 0.0050 mas/yr²`. Pro dlouhoperiodického průvodce by ne-radiální orientace implikovala `~21.6 mas/yr²` (izotropní pravděpodobnost naladění přesně do zorného paprsku $P < 3 \times 10^{-8}$; alternativou je krátkoperiodický aliasing nebo skok v DACE datech).
   * **3 severní M-trpaslíci s nejsilnějším napětím vůči Gaia DR4 `AllSourceRvs`** (po přesné korekci na $D/\sqrt{12}$ a Monte Carlo testu Abbeovy statistiky): **`GJ 1151`** (`+474.1 m/s/yr`, predikovaný posun `2.50 km/s`, `D/√12 = 0.722`, 64 transitů, `p = 0.99971`, `Abbe = 1.245`, MC $P < 2 \times 10^{-4}$), **`G 144-25`** (`+306.4 m/s/yr`, 26 transitů, `p = 1.00000`), **`G 111-47`** (`+269.9 m/s/yr`, `D/√12 = 0.407` vs. `std_rob = 0.365 km/s`, 34 transitů, `p = 0.99993`). *(Zbývající 3 severní M-trpaslíci `G 203-42`, `Ross 64`, `Ross 1015` leží uvnitř šumové podlahy Gaia RVS a po auditu je NEoznačujeme za vyvrácené!)*
4. **Pozitivní znaménková asymetrie DACE `accel_spect` (pouze jako empirické pozorování):** `91 kladných / 35 záporných` u jednotlivých hvězd (`72.2 %`, binom. $p = 6.36 \times 10^{-7}$), přítomna na severu i jihu. Robustní Theil–Sen regrese bez Barnardovy hvězdy a bez y-řezu dává `sklon = -0.011` (95% CI `[-0.326, +0.283]`), `intercept = +0.186 m/s/yr` — tedy nejde ani o čistý HARPS-2015 efekt, ani o globálně neodečtené sekulární zrychlení; příčina vyžaduje kontrolu epochálních DACE křivek.

### 1.3. Transit-level refit surové astrometrie `van Maanen's Star` (`2552928187080872832`)
* Oficiální Gaia DR4 `NssMultipleOrbits` (`OrbitalAlternativeJerk`, v `GaiaExoplanetCandidates` s `proba = 0.960`) udává $|\mathbf{a}| = 1.331\,\mathrm{mas/yr^2}$ (kolineární s PM, což by pro perspektivní zrychlení vyžadovalo absurdní $v_r \approx -940\,\mathrm{km/s}$!) + jerk + orbitu $P = 6.238\,\mathrm{d}$.
* **Po kolapsu 711 CCD měření na 81 nezávislých transitů** (eliminace vnitro-transitní korelace dle Codex `B4`, s konzervativní chybou $\max(\sigma_{\rm formal}, \sigma_{\rm emp})$):
  * `5p` (`k=5`): $\chi^2 = 124.49$, `BIC = 146.46`
  * **`6p` (čistě 1D perspektivní zrychlení podél PM, `k=6`): $\chi^2 = 107.81$, `BIC = 134.17` (`ΔBIC = -12.3`, VÍTĚZ!), `rv_astrom = -15.17 ± 3.71 km/s`** (v těsné shodě s Kervellovým `NSD = -12.03 ± 3.43 km/s`).
  * `7p` (`k=7`): $\chi^2 = 104.09$, `BIC = 134.85`; `9p` (jerk, `k=9`): $\chi^2 = 103.96$, `BIC = 143.51`; `7p + Kepler(P=6.238d, e=0.685, k=11/12)`: $\chi^2 = 95.75$, `BIC = 144.09 / 148.49`.
  * **Přímý test oficiálního NSS zrychlení `(+0.615, -1.180) mas/yr²` na 81 AGIS transitech: $\chi^2 = 63{,}998.44$ ($\chi^2/\mathrm{dof} = 842.08$)!**
  * Interleaved 5-fold CV (dle Claude `P2-2`) potvrzuje převahu `7p` (`1.439`) nad `5p` (`1.749`) i `9p` (`1.520`), a sken volných period (`2–1000 d`, 2000 period) nenašel žádný signál na `6.238 d`.
  * *Hranice tvrzení:* Refit běží nad `used_by_agis_al == True` transity; plná validace našeho epochálního fitu na 50 kontrolních hvězdách (u `AW Per` dává 69 transitů `0.9247 ± 0.0127` vs. oficiální `0.9269 ± 0.0154 mas`, shoda `2.2 μas`) a srovnání s přesnou NSS maskou outlierů zůstává podmínkou pro povýšení metody na `QUALIFIED`.

### 1.4. Gaia DR4 `vari_microlensing` — kolaps kovariance chyb na `0.0` a `1e-19` u nenulových paralax
* U **`600 / 1,360` řádků** je `paczynski2_parallax_east != 0`, ale jeho chyba `paczynski2_parallax_east_error == 0.0` přesně (`553` pro `north`), a dalších **`320` řádků** má nenulovou chybu pod `1e-4` klesající až k **`2.17 × 10⁻¹⁹`** (`5.` percentil `1.74 × 10⁻¹⁸`)! Jde o kolaps kovarianční matice / ořez na hranici (nikoli zafixované nulové $\pi_E$, protože samotné $\pi_E \ne 0$). Jde o důležité schéma/katalogové upozornění pro Gaia DPAC (mimo rozsah Kervellova článku).

---

## 2. Co jsme po Round-2 auditu poctivě ODDĚLILI, OPRAVILI nebo STÁHLI (Epistemická hygiena DDRA)

Právě zde se ukázala síla slepého auditu Claude Opus + Codex `gpt-6.1-sol`. Místo abychom tato zjištění maskovali, **všechna jsme empiricky přetestovali a poctivě upravili**:

| Původní tvrzení (před auditem) | Zásah auditora (P0/P1) | Empirický výsledek ověřovacího testu | Konečný verdikt & náprava |
|---|---|---|---|
| **Wide binaries: „40 % skrytých SB1 jako smoking gun MOND iluze“** | Claude `P0-4`, Codex `W1–W3` | Z `27/69 (39.1 %)` párů s `\|ΔRV\| >= 2 km/s` vysvětlí **čistý Gaia RVS šum `25.6/69 (37.1 %)`** (`med drv_err = 2.30 km/s`; `0/69` je `>3σ` nad šumem)! Dopředná 100k Newton simulace ukázala bias řezu `\|ΔRV\|<2` jen `-0.54 %`. Čisté řezy (`drv_err<1.5` samotný `0.988±0.135`, škálový řez `0.973±0.130`, Gold `0.999±0.099`) dávají nulový boost s cluster-CI `[0.74, 1.31]`. | **STÁHNUTO „40 % SB1“ i „úplný rozklad“.** Přeformulováno do `DEAD-25`: surový `+27 %` boost není robustní vůči výběru/kvalitě RVS; rozhodnutí Newton vs. MOND zůstává na 36 regionech neuzavřené. |
| **32 VIM Cepheids: „`\|D_VIM\|` vs. amplituda (`ρ=-0.58`) potvrzuje flux dilution a vyvrací chromaticitu“** | Claude `P0-3`, Codex `C1` | **`Spearman(peak_to_peak_g, σ_D) = -0.691 (p = 1.18e-5)`** a **`SNR = \|D\|/σ_D` nekoreluje (`ρ = -0.223, p = 0.220`)**! Přesně podle Riceova/detekčního zkreslení předpovězeného Claudem. | **STÁHNUTO kauzální tvrzení o flux dilution i vyvrácení chromaticity.** `AW Per` ponecháno jen jako interní benchmark (v čekání na autentizaci `1.092 mas` z primárního článku). |
| **DACE asymetrie: „HARPS-2015 fiber step jako příčina“ + „6/6 severních M-trpaslíků zcela plochých“** | Claude `P0-5/P0-7`, Codex `A4–A7` | Theil–Sen bez Barnardovy hvězdy dává `slope = -0.011`, `intercept = +0.186` (ani HARPS-only, ani čisté sekulární zrychlení). Po opravě `D/√12` mají silné napětí vůči RVS jen **3 ze 6** (`GJ 1151`, `G 144-25`, `G 111-47`). | **STÁHNUTA atribuce HARPS-2015 i „6/6 plochých“.** Ponecháno jen jako čistá empirická položka pro corrigendum. |
| **Firewall: `E4 = 1.63e242` a `POPPER combined_e = 2.17e267`** | Claude `P0-1`, Codex `G7–G9` | `E4` nemá stochastickou nulovou hypotézu (fixní vada tabulky) a součin násobil závislé DACE testy a cirkulární `E1`. | **KOMPLETNĚ ODSTRANĚNO** z reportingu i z dopisu Kervellovi. |
| **Track 1E: Gravitační rudý posuv izolovaných WD (`β = 1.372 ± 0.129`)** | Claude `P0-6`, Codex `E2–E3` | Hodnota `β = 1.372 ± 0.129` je v **`2.9σ` napětí s OTR** ($\chi^2 = 12.4$ pro 2 dof, $p \approx 0.002$) a 2 ze 4 RV pocházejí ze sekundárních kompilací. | **PŘEKLASIFIKOVÁNO** výhradně na jednoodstavcový budoucí návrh měření ze SPY UVES spekter (`J/A+A/638/A131`), bez citování `β`. |
| **Track 3 DCEP populace: „vylučuje posun $H_0 > 1\%$“** | Claude `P1-20`, Codex `C6–C7` | 75 shardů (`N = 59`, 2 nahrazené) nereprezentuje jasné SH0ES kalibrátory a bootstrap s 57 nulami generoval degenerovanou dolní mez `0.0000 %`. | **STÁHNUTO obecné omezení $H_0$.** Reportováno čistě jako `2/59 (3.4 %)` nahrazených paralax v nekalibrátorovém vzorku. |
| **Track 5 AGB/Mira: „ICP dokazuje `G_mag` jako jedinou kauzální příčinu“** | Claude `P1-24`, Codex `AGB1` | $l_{\rm ph} = \mathrm{AEN} \cdot d$ je deterministickou funkcí prostředí $d$, což porušuje předpoklad ICP. | **ODSTRANĚNA ICP interpretace.** Zúženo do `DEAD-24` jen na dominanci šumové podlahy surového AEN u vzdálených LPV. |

---

## 3. Kryptografický zápis do DDRA ledgeru (Plná auditní stopa)

V souladu s jednomyslným verdiktem obou slepých auditorů (**`PROVISIONAL`** pro metodu, **`REVISE`** pro všechny 4 dead-endy) bylo do [ddra_method_feedback.jsonl](file:///D:/BlobMath/BlobMath_20261201/ledgers/ddra_method_feedback.jsonl) zapsáno 6 nových hash-chainovaných záznamů (`seq 37–42`):

| `seq` | Typ | Identifikátor | Stav / Verdikt | SHA-256 (`entry_sha`, prvních 16 znaků) |
|---:|---|---|---|---|
| 37 | `METHOD_PROPOSAL` | `gaia_dr4_kepler_closure_and_epoch_veto_v1` | Kategorie `C02_DATA_HYGIENE_DIAGNOSTICS`, ref: [gaia_dr4_forensic_methods.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/kervella_gaia_dr4_ddra_20261206/scripts/gaia_dr4_forensic_methods.py) | `f102de89d02edb29...` |
| 38 | `EMPIRICAL_FEEDBACK` | `kervella_gaia_dr4_r1_20261206_dev_provisional` | `split=dev`, `disposition=DEVELOPMENT_REVIEW` (**PROVISIONAL**, `V1_SPEC_OR_SMOKE_ONLY`, `independent_audit=true`) | `2472442abee9ad1c...` |
| 39 | `DEAD_END_WRITEBACK` | `DEAD-22` | Nulová agregátní PM-kolinearita v `NssAccelerationAstro` & `OrbitalAlternativeJerk` (vč. Top-50 $\mu\varpi$ a $\mu^2\varpi$ ocasů) | `a27b8a22abf00b5a...` |
| 40 | `DEAD_END_WRITEBACK` | `DEAD-23` | Těžké `PAIR_M1` ($m_2 > 3\,M_\odot$) nedokládají čistou BH populaci (`51.7°` vs `2.8°`, `58/68` při `2×` inflaci chyb, 10/10 triply/blendy) | `e11366d4fbf69c88...` |
| 41 | `DEAD_END_WRITEBACK` | `DEAD-24` | Surové `AEN * d` na vzdálených LPV je podlahově dominované (nevyvrací konvekční astrometrii blízkých Mir) | `e2f73c8b54e6a0d5...` |
| 42 | `DEAD_END_WRITEBACK` | `DEAD-25` | Surový `+27 %` wide-binary boost kolabuje pod RVS kvalitou/výběrem (`0.97–1.00`); Newton vs. MOND zůstává neuzavřený | `30036fe4d5fb0c58...` |

* **Neměnný auditní svazek:** [R2_INDEPENDENT_AUDIT_BUNDLE_20261206.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/kervella_gaia_dr4_ddra_20261206/council/R2_INDEPENDENT_AUDIT_BUNDLE_20261206.md) (`64,848 B`, SHA-256: `399b154ef6215eacf3cef1d4c4ac377dabbf378d3e61f1deb3824d6844d79210`).
* **Ověření integrity (`ddra feedback verify`):** `passed: true`, `entries: 42`, `issues: []`, receipt uložen v [ddra_writeback_receipt.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/kervella_gaia_dr4_ddra_20261206/results/ddra_writeback_receipt.json).

---

## 4. Připravený e-mail pro prof. Pierra Kervella (100% auditovaný, striktně v rozsahu jeho corrigenda)

Oba auditoři se naprosto shodli: prof. Kervella nyní sbírá konkrétní, čistě reprodukovatelné položky pro corrigendum `NearestStarsDynamics`. E-mail musí být stručný, technicky precizní, **bez DDRA žargonu**, s přiloženým CSV [kervella_nsd_corrigendum_items.csv](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/kervella_gaia_dr4_ddra_20261206/results/kervella_nsd_corrigendum_items.csv), a **zcela vynechat** spekulativní témata (`HARPS-2015`, `H0`, `MOND`, `AGB`, `β` pro gravitační rudý posuv).

> **Subject:** Follow-up checks on `NearestStarsDynamics` for the upcoming corrigendum (CSV attached)
>
> Dear Prof. Kervella,
>
> Thank you very much for your kind reply and for confirming the three cases. Since you are collecting community checks ahead of the corrigendum, I ran a systematic check on the `NearestStarsDynamics` table and summarized the concrete, reproducible items in the attached CSV (`kervella_nsd_corrigendum_items.csv`, 17 rows with Gaia DR4 `source_id`s and exact column values):
>
> 1. **Missing spectroscopic RV (`rv_spect = NaN`) convention in `model_type = 'acc'` (notably nearby white dwarfs):** For 11 sources with `rv_spect = NaN` and `accel_tan_snr > 2` (including Wolf 489, LAWD 37, CD-32 5613, HL 4, van Maanen's Star, and LAWD 26), `persp_accel` is strictly perpendicular to proper motion (`cos(persp_accel, pm) = 0.00000`, consistent with omitting the radial perspective term), and the reported `accel_tan` is closely aligned with proper motion (`|cos(accel_tan, pm)| = 0.85–1.00`). Could you confirm whether this is an intentional convention (so that `rv_astrom` can be extracted from the raw tangential acceleration)? If so, an explicit note or flag in the corrigendum could help users avoid misinterpreting `accel_tan` as an orbital companion signal.
> 2. **Negative uncertainty sentinel on EV Lac (`source_id = 1934263333784036736`):** In the `model_type = 'lin'` row, `rv_astrom_error = -0.0010 km/s`.
> 3. **DACE `accel_spect` outliers & positive sign excess:**
>    * **Tabit (`3288921720025503360`):** `accel_spect = +826.64 ± 39.80 m/s/yr` vs. `accel_tan = 0.0050 mas/yr²` (a long-period companion would require ~21.6 mas/yr² unless oriented within ~0.01° of the line of sight, suggesting an RV-input offset or short-period aliasing in DACE).
>    * **Three northern M dwarfs with large positive DACE slopes vs. Gaia DR4 `AllSourceRvs`:** `GJ 1151` (`+474.1 m/s/yr`, predicted 5.3-yr drift `2.50 km/s`, `D/√12 = 0.722 km/s` vs. 64 RVS transits with `p = 0.99971`, `Abbe = 1.245`), `G 144-25` (`+306.4 m/s/yr`), and `G 111-47` (`+269.9 m/s/yr`, `D/√12 = 0.407` vs. `std_rob = 0.365 km/s`).
>    * More broadly, among single `lin` stars with DACE trends, 91/126 (`72.2%`) have positive `accel_spect` across both northern and southern declinations (leverage-robust Theil–Sen slope against `persp_accel_rv` excluding Barnard's Star is `-0.011`, intercept `+0.186 m/s/yr`). It may be worth checking whether mixed instrument offsets or secular-acceleration treatments entered the DACE inputs.
> 4. **External DR4 NSS note (outside `NearestStarsDynamics`, for possible forwarding to the NSS team):** For **van Maanen's Star (`2552928187080872832`)**, your `NearestStarsDynamics` `rv_astrom = -12.03 ± 3.43 km/s` agrees well with our transit-averaged WLS refit of the 81 AGIS-used transits in `EpochAstrometryGoldenSample` (`-15.2 ± 3.7 km/s`, `6p` perspective model `BIC = 134.2`), whereas Gaia DR4 `NssMultipleOrbits` (`OrbitalAlternativeJerk`) reports `|a| = 1.331 mas/yr²` collinear with proper motion (equivalent to `v_r ≈ -940 km/s` and giving `χ² = 63,998` against the 81 AGIS-used transits).
>
> As a small side note for future work, combining your Gaia DR4 astrometric `rv_astrom` values for nearby isolated white dwarfs with fresh line-core re-measurements of archival VLT/UVES (SPY) spectra could offer an attractive direct test of white dwarf gravitational redshifts—and separately, we have also noticed a strong central-force / Kepler-closure inconsistency in high-mass `NssMasses` (`PAIR_M1`) entries that we plan to report through the Gaia Helpdesk once we complete datamodel checks.
>
> Best regards,  
> Robert

---

## 5. Další volitelné „daredevil“ kroky pro pokračování výzkumu

1. **Povýšení `gaia_dr4_kepler_closure_and_epoch_veto_v1` na DDRA `QUALIFIED` (`V4`):** Spustit benchmark epochálního refitu na 50 kontrolních hvězdách z `EpochAstrometryGoldenSample`, zkalibrovat falešně pozitivní míru na simulovaných vázaných dvojhvězdách/triplech (vysvětlení `3/60 = 5 %` u kontrol), ověřit přesnou dokumentaci `NssMasses.flag` & `physical_flags` a vyhodnotit na čerstvém holdout vzorku -> samostatný technický report pro Gaia DPAC / *A&A* Research Note.
2. **Celoblohové škálování širokých dvojhvězd (Track 4):** Rozšířit čistý pipeline z 36 regionů (`N = 41` v 5–20 kAU) na plnou oblohu Gaia DR4 (`~10×` větší statistika, `SE ~ 0.03`) s plným dopředným modelováním výběrové funkce RVS pod Newtonem i MOND+EFE.
3. **Přímá analýza spekter SPY VLT/UVES (`J/A+A/638/A131`) pro bílý trpaslíky (Track 1E):** Změřit čisté laboratorní posuny jádra Hα / Ca II u `Wolf 489`, `LAWD 26`, `CD-32 5613`, `LAWD 37` a vyřešit současné `2.9σ` napětí vůči OTR.
