# Závěrečný report Fází 8–9 a devítifázové uzavření: Gaia DR4 Frontiers (`ZP-v4` & slepá replikace `ZP-v5`)

> [!IMPORTANT]
> **Konečný verdikt governance (0 override napříč všemi 9 fázemi, DDRA `seq 83–135`, `passed: true`, `issues: []`):**
> - **`gaia_dr4_aenfree_eccentric_epoch_search_v4`:** zůstává jednomyslně **`QUALIFIED` (`V4_INDEPENDENT_REPLICATED`, DDRA `seq 123`)** výhradně jako kalibrovaný slepý trigger v zamčeném obalu.
> - **`gaia_dr4_bright_red_zp_chain_v4` (Fáze 8, `seq 131`) i `gaia_dr4_bright_red_zp_chain_v5` (Fáze 9, `seq 135`):** **ZŮSTÁVAJÍ PŘÍSNĚ `PROVISIONAL` (`DEVELOPMENT_REVIEW`)** — povýšení nebylo uděleno, protože přísný slepý audit a následná 100 % slepá replikace na zcela disjunktních oblastech oblohy poctivě falsifikovaly zamčenou bránu `Z2` (`−2,66σ` vs limit `< 2,5σ`) a odhalily reálnou fyzikální a metodickou strukturu v datech Gaia DR4. **Neproběhl žádný p-hacking ani přepisování bran.**

---

## 1. Proč pokus o povýšení `ZP-v3 → ZP-v4 → ZP-v5` přinesl cennější vědu než vynucený odznak

### Fáze 8 (`gaia_dr4_bright_red_zp_chain_v4`, zámek `6abffdc`, běh `5e4c1d0`, DDRA `seq 130–131`)
V reakci na Fázi 7 jsme postavili `ZP-v4` na 7 kulových hvězdokupách obou polokoulí (`4 Sever + 3 Jih`, `N = 46 304`), 6 poli LMC (`[0,15; 0,90]`, `N = 21 416`) a 4 poli SMC (`[0,15; 0,90]`, `N = 8 601`) s nulovým řezem v paralaxe, 100 % `astrometric_params = 95` a auditem `parallax_pseudocolour_corr`. Mechanicky prošlo **5/5 bran** a Codex reprodukoval všech **`802/802`** číselných hodnot bit-přesně offline.

**Přísně slepý duální audit však vrátil jednomyslné `NO` (`PROVISIONAL`):**
1. **OpenAI Codex** nezávisle prokázal, že **`78,41 %` (`6 744 / 8 601`)** hvězd v SMC `[0,15; 0,90]` leží při mediánu `BP − RP = 0,854`, `G = 19,14` (`M_G ≈ +0,16`) — jde o **modře posunutý kovově chudý red-clump SMC**, nikoli čistou hlavní posloupnost.
2. **Claude Opus** upozornil na recyklaci středů polí LMC z Fáze 7, nevysvětlený skok LMC `[0,2; 0,6)` mezi Fází 7 a 8, a na **`7,4–9,7 μas` nesoulad** mezi severně vychýlenou Milliquas QSO kotvou (`N = 3` při `δ < −45°`) + mosty oproti geometrickým EB paralaxám LMC a SMC.
3. **Pozitivní diagnostický přínos Fáze 8:** Silné sklony `d(ϖ)/d(δν_eff)` pozorované na 7-GC (`+7,95σ`), LMC (`+7,07σ`) a SMC (`+3,12σ`) odpovídají přibližnému formálnímu očekávání z publikované 6p kovariance `parallax_pseudocolour_corr` (rezidua `+0,25σ`, `−1,05σ`, `+0,12σ`; na bílých trpaslících Blue WB zůstává reziduum `+2,50σ`).

![Fáze 8 ZP-v4](C:/Users/OFFICE3/.gemini/antigravity/brain/0ff9f9f4-542b-4c4a-8f61-02dd7f282100/fig_p8_1_zp_v4_multihemisphere_qualified.png)

---

### Fáze 9 (`gaia_dr4_bright_red_zp_chain_v5`, zámek `5f5151b`, běh `6b3a408`, DDRA `seq 134–135`)
Abychom poctivě otestovali všechny námitky obou auditorů najednou, zamkli jsme **100 % slepou, zcela disjunktní replikaci** (`0` překryv se všemi `127 495` předchozími hvězdami Fází 7–8; `21/21` přímá shoda SHA-256 working-tree i přímých Git blobů; **`810/810`** skalárů bit-přesně reprodukováno Codexem offline):
- **8 zcela nových GC obou polokoulí** (`M92, M71, M12, M10` [Sever] + `M22, M55, NGC 3201, NGC 6541` [Jih]) s Harris (2010) deredenovaným CMD výběrem čistých trpaslíků hlavní posloupnosti (`M_{G,0} > +3,8`, `N = 15 491`, `Δϖ = −3,19 ± 2,00 μas`, `χ²/dof = 2,38`).
- **6 zcela nových rotovaných vnějších polí LMC** (`r = 4,8°`, deredenovaný čistý horní MS `(BP − RP)_0 ∈ [0,05; 0,55]`, `N = 13 693`, `Δϖ = +2,91 ± 1,12 μas`, `χ²/dof = 0,63`).
- **4 zcela nová rotovaná dvouvrstvá pole SMC** (`r = 2,3°`), poctivě oddělující čistý modrý MS (`N = 913`, `Δϖ = −0,22 ± 3,26 μas`) od vyvinutého RC/RGB (`N = 45 007`, `med M_{G,0} = +0,11`, `Δϖ = +0,45 ± 1,35 μas`).
- **12-pixelový výběr Gaia DR4 QSO (`gaiadr4.qso_candidates`, `MOD(source_id,10)=0`):** ořezaný rozsah `1 936–8 174` QSO/pixel (součet `56 361`; globálně `56 284`), reziduum po odečtu `tentative_parallax_bias`: **`+1,03 ± 0,57 μas`** IVW (`+1,14 ± 0,68 μas` rovnoměrně, `χ²/dof = 0,99`).

#### Výsledky 5 zamčených bran `ZP-v5` (`ALL_5_GATES_PASS = False`)

| Brána | Stav | Klíčové auditově ověřené měření |
|---|---|---|
| **Z1** (Disjunktnost, hygiena, přesnost) | **PASS** | `0` překryv s `127 495` předchozími hvězdami, `0` pre-filter chyb, všechny `N` a `SE` limity splněny |
| **Z2** (Kompatibilita čistých MS mostů) | **FAIL** | **`8-New-GC − LMC-New = −6,10 ± 2,29 μas` (`−2,66σ` vs limit `|z| < 2,5`)**; společné `χ²/dof = 3,66` |
| **Z3** (Sever–Jih, crowding, Mid-tier PM) | **PASS** | N−S `−0,90σ`; crowding `+1,19σ`; agregátní Mid tight-PM posuny `−0,02`, `−0,13`, `+0,12 μas` (M71 `+1,96 μas`; faint-tier netestován) |
| **Z4** (Lokální Magellanic uzavření bez `5,85` flooru) | **PASS** | Lokální `12°` QSO + slepý most vs EB: LMC mezera `+0,31 ± 2,21 μas` (`+0,14σ`), SMC `+3,69 ± 3,98 μas` (`+0,93σ`) |
| **Z5** (Externí Stassun+16 EB & VLBI) | **PASS** | Všechny 4 varianty řetězce (`+0,61` až `+14,16 μas`) uvnitř `< 2,5σ` (široká nejistota externích kotev `±9,6` až `±19,6 μas`) |

![Fáze 9 ZP-v5](C:/Users/OFFICE3/.gemini/antigravity/brain/0ff9f9f4-542b-4c4a-8f61-02dd7f282100/fig_p9_1_zp_v5_blind_discovery.png)

---

## 2. Povinné auditní výhrady (Claude Opus + OpenAI Codex, Fáze 9)

> [!WARNING]
> Všechna níže uvedená omezení musí zůstat u jakékoli citace `ZP-v5`:
> 1. **`ZP-v5` je přísně `PROVISIONAL` (`DEVELOPMENT_REVIEW`, `seq 135`):** selhala zamčená brána `Z2` (`−6,10 ± 2,29 μas`, `−2,66σ`), primární varianta (`+0,61 ± 6,24 μas`) kombinuje mosty zamítnuté branou `Z2` (`χ²/dof = 3,66`) a čtyři varianty řetězce se rozprostírají od **`+0,61` do `+14,16 μas`** — systematika volby řetězce přesahuje měřicí chybu; žádná hodnota `ZP-v5` není kvalifikovaným nulovým bodem.
> 2. **DR4 QSO reziduum (`+1,03 ± 0,57 μas`):** jde o reziduum vybraného vzorku po odečtení `tentative_parallax_bias` z interní Gaia klasifikace bez spektroskopické validace čistoty (zbytkové hvězdy posouvají reziduum nahoru); `~2,4σ` rozdíl proti severnímu Milliquas (`98` sdílených ID) není jednoznačně připsán jen pokrytí oblohy.
> 3. **Lokální Magellanic uzavření (`Z4`):** sdílí hvězdy střední jasnosti mezi oběma stranami (`mezera ≈ Faint − QSO − EB`, kovariančně korigovaně `0,140σ` / `0,939σ`), používá překrývající se `12°` QSO oblasti, nemodeluje sklon LMC ani hloubku SMC a použitá nejistota `Graczyk+2020` (`±0,12 μas`) vynechává publikovanou systematickou složku `±0,81 kpc` (`±0,24 μas` celkem). Test těsného PM proběhl jen na Mid-tieru, nikoli na faint-tieru.
> 4. **Post-hoc kombinovaný kontrast P8+P9:** pevná inverzně-varianční kombinace GC vs LMC kontrastů dává **`−3,47 ± 1,11 μas` (nominálně `3,13σ`, nikoli `3,4σ`)** napříč neidenticky definovanými vzorky — jde o nevysvětlené napětí mezi mosty (smíchané s barvou, `G`, crowdingem, scan-law a možnou kontaminací nízko-galaktických GC `M71/M22`), nikoli o izolovaný chromatický efekt či objev korigovaný na multiplicitu.
> 5. **Empirická rezerva `5,85 μas` & `H₀`:** hodnota `5,85 μas` je zděděná empirická 10-pixelová rezerva z Fáze 3 (`scripts/27`), nikoli univerzální ESA předepsaný floor; všechny hodnoty SH0ES `H₀` jsou výhradně fixně-ZP citlivostní čísla a adaptivní historie `ZP-v1 → ZP-v5` je plně přiznána.

---

## 3. Finální souhrn celého devítifázového projektu & odkazy

| Program / Metoda | Konečný DDRA status | Ledger `seq` | Git Commit | Klíčové ověřené číslo |
|---|---|---|---|---|
| **P2: `gaia_dr4_aenfree_eccentric_epoch_search_v4`** | **`QUALIFIED` (`V4_INDEPENDENT_REPLICATED`)** | `122–123` | `2058e87` / `0e7f82d` | `7/543 = 1,29 %`, nulls `2/300` (`q99=14,46`), inj `98,8 %`, NSS `51/51` (`98,0 %` `<5 % P`) |
| **P1: `gaia_dr4_bright_red_zp_chain_v3 / v4 / v5`** | **`PROVISIONAL` (`DEVELOPMENT_REVIEW`)** | `124–135` | `5f5151b` / `6b3a408` | 12-pix DR4 QSO `+1,03 ± 0,57 μas`; Z2 fail `−2,66σ` (P8+P9 `−3,47 ± 1,11 μas`, `3,13σ`); varianty `+0,6`–`+14,2 μas` |
| **P3: Surová epochová konvekce Mir** | Ověřený fyzikální signál | Fáze 4 | `61a106c` | `12,83×` excess RMS (`0,683` vs `0,0532 mas`, `p = 7,31×10⁻¹⁰`) |
| **P4: Široké dvojhvězdy (Newton+triples vs QUMOND)** | **`INCONCLUSIVE`** | Fáze 4 | `61a106c` | Poměr `1,195 ± 0,122` (`Δln L = +0,39`) |
| **Firewall negativních výsledků** | Trvale zapsáno | `DEAD-34`–`46` | — | 13 falsifikovaných postupů, **0 override** |

### Přímé soubory k odevzdání
- **Aktualizované 6stránkové publikační PDF (Fáze 1–9):** [gaia_dr4_frontiers_20261207.pdf](file:///C:/Users/OFFICE3/.gemini/antigravity/brain/0ff9f9f4-542b-4c4a-8f61-02dd7f282100/gaia_dr4_frontiers_20261207.pdf) (kopie v repozitáři: [manuscript/gaia_dr4_frontiers_20261207.pdf](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/manuscript/gaia_dr4_frontiers_20261207.pdf))
- **Aktualizovaný LaTeX rukopis & bibliografie:** [gaia_dr4_frontiers_20261207.tex](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/manuscript/gaia_dr4_frontiers_20261207.tex), [references.bib](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/manuscript/references.bib)
- **Imutabilní duální auditní balíčky Fáze 8 & Fáze 9:** [PHASE8_DUAL_AUDIT_BUNDLE_20261207.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/council/PHASE8_DUAL_AUDIT_BUNDLE_20261207.md), [PHASE9_DUAL_AUDIT_BUNDLE_20261207.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/council/PHASE9_DUAL_AUDIT_BUNDLE_20261207.md)
- **Kryptografický manifest `21/21` Git-blob SHA-256 & DDRA potvrzení (`seq 135`):** [MANIFEST_P9.sha256](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/MANIFEST_P9.sha256), [ddra_phase9_provisional_receipt.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/results/ddra_phase9_provisional_receipt.json)
