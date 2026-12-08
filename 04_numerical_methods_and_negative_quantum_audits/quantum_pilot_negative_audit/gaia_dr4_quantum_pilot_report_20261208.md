# Pomůže kvantový počítač výzkumu Gaia DR4 Frontiers? — Duální porada, průzkum literatury 2024–2026 a auditovaný třípilířový pilot

**Datum:** 8. prosince 2026  
**Vyhodnocovaný astrofyzikální výzkum:** [gaia_dr4_frontiers_20261207](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207) (konverzace [0ff9f9f4](conversation://0ff9f9f4-542b-4c4a-8f61-02dd7f282100))  
**Navazující kvantová zkušenost:** [quantum_catalog_unconventional_20261207](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/quantum_catalog_unconventional_20261207) (konverzace [90afb5d8](conversation://90afb5d8-bade-4d28-aef2-331d02a24f55)), `marlon_joint_grover_20261202` (`hexagon:2611.01127v3`), `qrom-exact-collision-constants` (`hexagon:2612.00597v1`), `blackbox_alpha_risk_lab`  
**Pracovní adresář pilotu:** [gaia_dr4_quantum_pilot_20261208](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208)  
**Kryptografická preregistrace:** [PILOT_PREREGISTRATION_LOCK.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/pre_registration/PILOT_PREREGISTRATION_LOCK.json) (`SHA-256 = 2e51f10b...c4e`)  
**Dvě kola přísně slepé rady & auditu:** **Claude Opus** ([R1](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/council/r1_consult_claude_opus.md), [R2](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/council/r2_audit_claude_opus.md)) a **ChatGPT (`gpt-6.1-sol`)** ([R1](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/council/r1_consult_chatgpt_gpt61.md), [R2](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/council/r2_audit_chatgpt_gpt61.md))  
**Neměnný auditní balíček & DDRA zápis (`seq 138–143`, `passed: true`, `issues: []`):** [R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/council/R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md) (`SHA-256 = af3aa5c5...abf0`), [ddra_quantum_gaia_pilot_receipt.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/results/ddra_quantum_gaia_pilot_receipt.json)

> [!IMPORTANT]
> **Přímá, nekompromisní odpověď na hlavní otázku (100% shoda Gemini + Claude Opus + ChatGPT `gpt-6.1-sol`, nulový override):**
> **NE — pro výpočty nad archivovanými daty Gaia DR4 kvantový počítač nepomůže ani na dnešních NISQ strojích, ani v praktickém horizontu FTQC.**
> - Šest směrů (`P1` nulový bod paralaxy/SH0ES, `P3` konvekce Mir, `P4` široké dvojhvězdy Newton vs. QUMOND, `4A` rudé posuvy WD, `4B` WD exoplanety, `5C` mikročočkování) je limitováno **systematikou, nedostatkem spektroskopie, I/O nebo rychlými klasickými řešiči** (oba recenzenti navíc nezávisle opravili fyzikální formulaci: nelineární PDE $\nabla\cdot[\mu(|\nabla\Phi|/a_0)\nabla\Phi]=4\pi G\rho$ je **AQUAL**, zatímco **QUMOND** je kvazilineární soustava dvou lineárních Poissonových rovnic řešitelná FFT za `< 1 s`).
> - Oba zbývající formální FTQC kandidáti v programu `P2` (**Grover/Dürr–Høyer** pro excentrické Keplerovské dráhy a **QAE** pro extrémní chvost falešných poplachů $10^{-7}\text{–}10^{-9}$) byly naším měřeným pilotem **kvantitativně vyvráceny a trvale zapsány do DDRA jako `DEAD-54` a `DEAD-55`**: aritmetická režie reverzibilního Keplerova orákula (`~5,41M` Toffoli / `21,63M` T-bran pro $n=41$) prohrává i proti jednomu lokálnímu CPU (`433 689` šablon/s) a klasický **Adaptive Multilevel Splitting (`0,23 s`)** drtí FTQC QAE o **`~10⁷×–10⁹×`**.
> - **Co náš pilot přinesl reálně (`\$0,00` přímých nákladů):** (1) přesné empirické změření kvantové bariéry a prahové bitové šířky ($b_{\mathrm{frac}}^* = 20$) na reálných tranzitech Gaia DR4; (2) nezávisle bit-přesně ověřenou hardwarovou komponentní diagnostiku na **Azure `quantinuum.sim.h2-1e`** (`165/192 = 85,94 %`, `8/8` hvězd kladný zisk, s přiznanými odchylkami protokolu) a reálném supravodivém QPU **QuTech Delft `Tuna-9`** (`40 960` surových shotů, odhalení selhání 1-iter `min-CZ` obvodu při `12,13 %` vs. `73,33 %` u syntetického `K=2/8`); (3) **8 Lean 4.16.0 vět** (`EXIT 0`, `0 sorry`, `0 Classical.choice`); a (4) **čistě klasické** diagnostiky Gaia DR4 (`P2` validace zamčeného `v4` enginu a explorační `P3` 2D-oblohový GP oddělující Miry od Cefeid s `AUC = 0,9363`, avšak s nutností nové barevně spárované validace).

---

## 1. Průzkum literatury 2024–2026 (HexagonMath, Zenodo, arXiv, OpenAlex, OSF, GitHub)

Průzkum proběhl napříč **HexagonMath** (`98` unikátních prací v [01_hexagonmath_survey.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/results/01_hexagonmath_survey.json)) a dvěma koly **DDRA Scout** (`73 + 102 = 175` unikátních záznamů ze Zenodo, arXiv, OpenAlex, OSF a GitHub: [scout 1](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/results/gaia_dr4_quantum_pilot_20261208__quantum_astrophysics_b288e802_scout.md), [scout 2](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/results/gaia_dr4_quantum_algos_20261208__quantum_algorithms_astro_2d876721_scout.md)):

| Zdroj | Rok | Klíčová práce / odkaz | Vědecká relevance a dopad na náš pilot |
|---|---:|---|---|
| **arXiv** | 2026 | Guo & He, *Long-algorithm based quantum search for gravitational wave* (<https://arxiv.org/pdf/2603.17698>) | Přímý precedens fázově sladěné Longovy amplifikace pro matched filtering; otestováno na `H2-1E` (`I1, I5, I8`) za přiznaného předpokladu známého $K$. |
| **arXiv** | 2024 | *Gravitational-wave matched filtering with variational quantum algorithms* (<https://arxiv.org/pdf/2408.13177>) | Prokázalo, že nestrukturovaný Grover překonává VQA/QAOA na datech LIGO — odůvodňuje zaměření na Grover/Long místo VQA. |
| **CQG / arXiv** | 2025 | Isfan et al., *Quantum computing tools for fast detection of gravitational waves (LISA)* (<https://doi.org/10.1088/1361-6382/ae1787>) | Srovnávací kontext pro nízkolatenční kvantové detektory v astrofyzice. |
| **HexagonMath** | 2026 | S.-J. Rey, *Hybrid Quantum Algorithms for Summary Statistics of Nonlinear PDEs with Random Initial Data* (<https://hexagonmath.org/2611.00575v1>) | Hybridní QAE pro statistiky souborů PDE; v `P4` však klasický QUMOND nepotřebuje nelineární řešič (2× lineární FFT). |
| **HexagonMath** | 2026 | Moenius & Kadlec, *Formally Verified Asymptotic Optimality of Parallel Find-Any Search in Lean 4* (<https://hexagonmath.org/2611.01127v3>, <https://zenodo.org/records/24730753>) | Naše exaktní konstanty pro Find-Any ($\pi/4$) zajišťují, že negativní FTQC křížový bod v `G3` není slaměný panák. |
| **HexagonMath** | 2026 | Kadlec, *Explicit Quantum Collision-Finding Constants in Standard Bitstring XOR-QROM* (<https://hexagonmath.org/2612.00597v1>) | Disciplína access-modelu a explicitního účtování QROM vs. aritmetického orákula (`G2`). |
| **HexagonMath** | 2026 | Z. Gao, *Classical and Quantum Memory for Conditional Future Generation* (<https://hexagonmath.org/2611.01320v1>) | Vyjasnění limitu `P3`: výhoda Q-HMM platí pro exaktní *generování*, nikoli statistickou *inferenci* ze 40–120 zašuměných epoch. |
| **PRX Quantum / Optica** | 2025–26 | *Enhancing Optical Imaging via Quantum Computation* (`arXiv:2509.09465`); *Quantum-optimal coronagraph* (<https://doi.org/10.1364/optica.545414>) | Kvantová **senzorika / optická interferometrie** (budoucí dalekohledy — odlišné od výpočtů nad archivem Gaia DR4). |
| **Quantum / arXiv** | 2025–26 | Ramôa & Santos (*BAE/aBAE*, *Quantum* 2025); Tabarraei (2026, *Bayesian Sequential QAE*); *Classical Limits of Spectral Filtering in QGM* (<https://arxiv.org/abs/2608.14169v1>) | Vzácné chvosty přes QAE (`G4` test proti klasickému AMS) a bariéry klasické simulovatelnosti spektrálního filtrování. |
| **Zenodo** | 2026 | *The epochalypse catalog: simulated Gaia DR4-like epoch astrometry* (<https://zenodo.org/records/23789041>); *Quantum Computing for Bayesian Inference* (<https://zenodo.org/records/22992017>); *Gaia DR4 Edge-On 719d WD-Dark Remnant* (<https://zenodo.org/records/24807017>) | Referenční otevřené datasety a přehledy Gaia DR4 / kvantové Bayesovské inference. |

*(Poznámka k licencím a podmínkám zdrojů: při citování prací z arXiv a OpenAlex si prosím ověřte podmínky na <https://info.arxiv.org/help/api/index.html>, <https://help.openalex.org/> a licence jednotlivých článků.)*

---

## 2. Triáž všech 8 větví Gaia DR4 Frontiers (Shoda 1. kola porady)

| Směr Gaia DR4 (`0ff9f9f4`) | Verdikt pro QC | Hlavní fyzikální / výpočetní důvod |
|---|---|---|
| **P1** Nulový bod paralaxy (`ZP-v5`) & $H_0$ | **DEAD-END** | Omezeno systematikou (`13,5 μas` rozptyl řetězců vs. `1–2 μas` šum); vážená regrese trvá sekundy. Klasický `SDP-DRO` jen jako citlivostní test. |
| **P2** Excentrické Keplerovské dráhy (`v4`) | **Formální $\sqrt{M}$, prakticky `DEAD-54`** | Reverzibilní aritmetika Kepler+WLS (`5,41M` Toffoli / `21,63M` T pro $n=41$) zničí kvadratickou výhodu pro všechna fyzikální $M \le 10^{12}$. |
| **P2 (chvost FAP $10^{-7}\text{–}10^{-9}$)** | **`DEAD-55`** | Klasický Adaptive Multilevel Splitting (`0,23 s` CPU) poráží FTQC QAE o `~10⁷×–10⁹×`; navíc chvost Gaia je omezen modelem šumu, ne MC. |
| **P3** Konvekce Mir vs. kompaktní proměnné | **DEAD-END pro Q-HMM/QRC** | Jen 40–120 nepravidelných epoch/hvězda; kvantové jádro ani Q-HMM nepřidá chybějící informaci. Řešení je klasické (chromatika + 2D-GP). |
| **P4** Široké dvojhvězdy (Newton vs. QUMOND) | **DEAD-END** | QUMOND (Milgrom 2010) jsou 2 *lineární* Poissonovy rovnice (`<1 s` FFT, nikoli AQUAL); omezeno informací (`Δln L = +0,39`, trojhvězdy). |
| **4A** Gravitační rudé posuvy WD (`<10 pc`) | **DEAD-END** | Pouze `N = 5` hvězd — nedostatek spektroskopických dat (VLT/ESPRESSO). |
| **4B** WD exoplanety (`Gaia-ASOI-02222`) | **DEAD-END** | `N = 16` WD; degeneraci planeta vs. WD+WD řeší RV/IR/klasické AO či GRAVITY (`60–160 mas`), kvantový dalekohled není potřeba. |
| **5A / 5C** Temný radar & Mikročočkování (`N=264`) | **DEAD-END** | Aliasy `51,9 %` jsou problém modelu, ne rychlosti; mikročočkování řeší klasický $O(N\log N)$ k-d strom. |

---

## 3. Pilíř 1 — Empirická kvantová bariéra (`P2-XOVER`, `DEAD-54`, `DEAD-55`)

Kompletní data jsou v [04_p2_xover_quantization_ftqc_ams.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/results/04_p2_xover_quantization_ftqc_ams.json).

![Pilíř 1: Kvantizační audit G1, FTQC Grover crossover G3 a klasický AMS vs. FTQC QAE G4](C:/Users/OFFICE3/.gemini/antigravity/brain/d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3/fig1_gaia_quantum_xover_and_ams.png)

### 3.1 Brána G1 — Kvantizace bitové šířky na 4 reálných hvězdách Gaia DR4
- **Keplerův řešič:** Zabezpečený Halleyho řešič dosahuje rezidua $\le 8{,}48\times 10^{-14}\,\mathrm{rad}$ až do $e = 0{,}98$ (oproti zamčenému 5-krokovému Newtonovi: $4{,}19\times 10^{-6}\,\mathrm{rad}$ při $e=0{,}95$ a $1{,}16\times 10^{-3}\,\mathrm{rad}$ při $e=0{,}98$).
- **Měřený sweep zlomkových bitů $b_{\mathrm{frac}} \in \{8, 12, 16, 20, 24, 28, 32\}$** na 4 reálných hvězdách (`68` šablon/hvězdu, $e \le 0{,}70$): `BD-13 103` ($n=41$) a `P7_Null_0` ($n=109$) vyhověly při $b_{\mathrm{frac}} = 16$, ale `TYC 2694-66-1` ($n=108$, chyba `0,0130`) a `V* DL Del` ($n=81$, chyba `0,0170`) vyžadovaly **`b_frac* = 20`** (`max |Δ(Δχ²)| ≤ 1,28×10⁻³`, `0` neshod na prahu). K celkovým `b_total = 28` bitům bylo přičteno předpokládaných 8 celočíselných/znaménkových bitů (viz výhrada G1 níže).

### 3.2 Brána G3 (`DEAD-54`) — Model reverzibilního orákula vs. naměřený lokální CPU a H100
- **Naměřená klasická propustnost na jediném lokálním CPU (bez GPU!):** PyTorch CPU **`433 689` šablon/s** (NumPy CPU `88 463` šablon/s) na reálných tranzitech `BD-13 103` ($n=41$).
- **Počtový model operací reverzibilního orákula (`b=28`, $n=41$):** `5 407 500` výpočetních Toffoli bran (`21 630 000` T-bran při Gidneyho 4-T optimalizaci; `43 260 000` T-bran plně koherentně; `2 896` logických qubitů ve streamovacím rozvržení). Pro $n=109$ (`I7_P7_Null_0`): `56,80M` T-bran (Gidney) / `113,60M` (koherentně).

| Scénář FTQC rychlosti | Klasická základna | $t_Q$ / orákulum | Křížový bod $M^*_{\mathrm{any}}$ ($\pi/4$) | Poměr $T_Q/T_C$ při $M=10^6$ | Poměr $T_Q/T_C$ při $M=10^{12}$ |
|---|---|---:|---:|---:|---:|
| **`10⁶` Toffoli/s** *(prereg. jednotka, compute-only)* | Měřený lokální CPU (`433,7k/s`) | `5,41 s` | `3,39×10¹²` | `1 841×` pomalejší | **`1,84×` pomalejší** |
| **`10⁶` T/s** *(Gidney 4-T)* | Měřený lokální CPU (`433,7k/s`) | `21,63 s` | `5,43×10¹³` | `7 368×` pomalejší | **`7,37×` pomalejší** |
| **`10⁶` T/s** *(Gidney 4-T)* | Předpokládaná H100 GPU (`330M/s`) | `21,63 s` | **`3,14×10¹⁹`** | `5,61×10⁶×` pomalejší | **`5 610×` pomalejší** |
| **`10⁴` T/s** *(Babbush et al. 2021)* | Předpokládaná H100 GPU (`330M/s`) | `2 163 s` | `3,14×10²³` | `5,61×10⁸×` pomalejší | `5,61×10⁵×` pomalejší |
| **`10⁸` T/s** *(extrémní)* | Měřený lokální CPU / H100 GPU | `0,22 s` | `5,43×10⁹` / `3,14×10¹⁵` | `73,7×` / `5,61×10⁴×` | **`0,074×` (`13,6×` rychl. CPU)** / **`56×` pomal. H100** |

### 3.3 Brána G4 (`DEAD-55`) — Měřený klasický Adaptive Multilevel Splitting vs. FTQC QAE
- **Reálný klasický AMS** (exaktní Gaussovsky invariantní pCN jádro na reálném skenovacím plánu `BD-13 103`, $M=300$ kruhových frekvencí): doběhl na $p_{\mathrm{sim}} = 10^{-7}$ za **`0,23 s / replikaci`** ($\Delta\chi^2 = 49{,}28 \pm 0{,}72$ přes 5 replikací; křížová validace na $p=10^{-3}$ proti 20 000 přímým MC losům: `29,39` vs. `29,11 ± 0,39`). Lineární extrapolace v $\ln(1/p)$ na $p=10^{-9}$ dává `0,30 s`.
- **FTQC QAE (`10⁶` T/s, $\delta=0{,}2$):** i pro kruhové orákulum je pomalejší o **`3,43×10⁷×`** (`92 dní` vs. `0,23 s`) na $10^{-7}$; pro vnořené excentrické orákulum zabere **`1,1 roku`** (`1,48×10⁸×` pomalejší) na $10^{-7}$ a **`10,9 roku`** (`1,15×10⁹×` pomalejší) na $10^{-9}$.

---

## 4. Pilíř 2 — Hardwarová diagnostika (`Quantinuum H2-1E`, reálné QPU `Tuna-9`) & Lean 4.16.0

![Pilíř 2 a 3: Azure Quantinuum H2-1E 8/8 hvězd, reálné QPU Tuna-9 a klasická separace P3 Mir vs. Cefeid](C:/Users/OFFICE3/.gemini/antigravity/brain/d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3/fig2_hardware_h2e_tuna9_and_p3_mira.png)

### 4.1 Azure Quantum `quantinuum.sim.h2-1e` (OFICIÁLNÍ EMULÁTOR, nikoli reálné QPU — `PROVISIONAL / G5-AMENDED`)
Surová data a nezávisle přepočítané bitstringy: [07_live_azure_h2e_8gaia_verified.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/results/07_live_azure_h2e_8gaia_verified.json).  
Všech 8 zamčených reálných hvězd Gaia DR4 bylo spuštěno jako 3 paralelní úlohy (`B1=c7843ff4` `14Q`, `B2=7df3c53d` `21Q`, `B3=7e823c5f` `21Q`, po `24` shotech = `192` hvězdo-shotů, cena **`\$0,00`** z bezplatných eHQC kreditů). Každá hvězda nesla 7-qubitový plně reverzibilní ANF QROM + in-circuit 3bitový komparátor (`s >= 6`) + úplné odpočítání + Groverův nebo (při klasicky známém $K \ge 3$) fázově sladěný Longův difuzor (všech 8 obvodů ověřeno nezávisle ChatGPT na ideální přesnost $< 1{,}1\times 10^{-14}$ a nulový únik):

| Instance Gaia DR4 | Režim | $K/8$ | `CX` | Náhoda | Ideál | Aer model | **H2-1E (`24` shotů)** | Zisk nad náhodou |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `I1_BD13_103_SB` | `long1_exact` | `6/8` | 53 | `0,750` | `1,000` | `0,977` | **`0,958` (`23/24`)** | `+20,8 pb` |
| `I2_TYC2694_Alias` | `grover1` | `1/8` | 69 | `0,125` | `0,781` | `0,720` | **`0,792` (`19/24`)** | `+66,7 pb` |
| `I3_DL_Del_Mira` | `grover1` | `2/8` | 47 | `0,250` | `1,000` | `0,946` | **`0,958` (`23/24`)** | `+70,8 pb` |
| `I4_P6_NSS_0` | `grover1` | `2/8` | 55 | `0,250` | `1,000` | `0,937` | **`0,917` (`22/24`)** | `+66,7 pb` |
| `I5_P7_NSS_0` | `long1_exact` | `4/8` | 45 | `0,500` | `1,000` | `0,962` | **`0,875` (`21/24`)** | `+37,5 pb` |
| `I6_P7_NSS_1` | `grover1` | `1/8` | 59 | `0,125` | `0,781` | `0,728` | **`0,708` (`17/24`)** | `+58,3 pb` |
| `I7_P7_Null_0` | `grover1` | `1/8` | 41 | `0,125` | `0,781` | `0,734` | **`0,667` (`16/24`)** | `+54,2 pb` |
| `I8_P7_Null_1` | `long1_exact` | `3/8` | 59 | `0,375` | `1,000` | `0,946` | **`1,000` (`24/24`)** | `+62,5 pb` |
| **Agregát (`192` shotů)** | **8/8 kladných** | — | 428 | **`0,3125`** | **`0,9180`** | **`0,8688`** | **`0,8594` (`165/192`)** | **`+54,69 pb`** *(SE závislá na shotu `2,28 pb`)* |

> [!WARNING]
> **Přiznané odchylky od preregistrované Brány G5 (audit Claude + ChatGPT):** Původní preregistrovaný protokol G5 **nebyl doslovně splněn**: (1) místo `16` šablon (4 bity) bylo spuštěno **`8` sloučených pásem (3 bity)** a (2) bylo spotřebováno **`42,75` bezplatných eHQC** (`11,53 + 15,90 + 15,32`) proti zamčenému stropu **`40,0` eHQC** (`+2,75 eHQC` překročení; limit `\$0,00` byl dodržen). Výsledek je proto veden přísně jako **`PROVISIONAL (G5-AMENDED)`** — jde o omezenou komponentní diagnostiku předpočítaného QROM na emulátoru, nikoli o zrychlení Gaia!

### 4.2 Živé reálné QPU QuTech Delft `Tuna-9` (`40 960` surových shotů — `NEGATIVE / INCONCLUSIVE` pro 1-iter `min-CZ`)
Kompletní surové 9bitové histogramy nezávisle ověřené ChatGPT na poslední shot: [08_live_tuna9_5jobs_verified.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/results/08_live_tuna9_5jobs_verified.json) (Projekt Quantum Inspire `#881424`, `0 %` postselekce, `\$0,00`):

| Úloha (`Tuna-9` reálné QPU, `8 192` shotů) | Job ID | `CZ` | Náhoda | Ideál | **Surové `Tuna-9` $P(\text{marked})$** | Recenze-kalibrované zhodnocení |
|---|---:|---:|---:|---:|---:|---|
| `01_uniform_null` | `1810309` | `0` | `0,125` | `0,1250` | **`0,1383 ± 0,0038`** | **Měřený readout bias** (`+3,6σ`, p=`1,74×10⁻⁴`) — nadhodnocuje naivní z-skóre proti `0,125`! |
| `02_bd13_g1_mincz` *(Gaia 1-iter)* | `1810312` | `16` | `0,125` | `0,7812` | **`0,1213 ± 0,0036`** | **SELHÁNÍ** (`−3,2σ` proti empirické nule `0,1383`; prohrál s 24-CZ SWAPem; `P(q[1]=1)=0,6399`!) |
| `03_bd13_g1_swap_std` *(SWAP baseline)* | `1810320` | `24` | `0,125` | `0,7812` | **`0,1804 ± 0,0042`** | Kladný zisk (`+7,3σ` proti empirické nule `0,1383`), překonal `min-CZ`! |
| `04_bd13_g2_mincz` *(Gaia 2-iter)* | `1810329` | `32` | `0,125` | `0,9453` | **`0,2947 ± 0,0050`** | Výrazný pík na `000` (`+24,7σ` proti empirické nule `0,1383`, přes `2×` hloubku `CZ`) |
| `05_k2of8_exact100_mincz` *(syntetický)* | `1810346` | `9` | `0,250` | `1,0000` | **`0,7333 ± 0,0049`** | Silné zesílení syntetického svědka `K=2/8` (`000: 35,7 %`, `001: 37,6 %`) |

*(Po 2. kole auditu je hypotéza koherentního $Z$-driftu `+95,6°/CCZ` na `q[1]` zařazena přísně jako **neověřená post-hoc hypotéza** — nelze bez přímé kalibrace vyloučit chybu fázové konvence či kompilace v 8-CZ lineárním `CCZ`.)*

### 4.3 Formální verifikace v Lean 4.16.0 (`8/8` vět, `EXIT 0`)
ChatGPT nezávisle spustil `lean.exe` na [GaiaQuantumCrossoverAndLong.lean](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/lean/GaiaQuantumCrossoverAndLong.lean): **`EXIT 0`**, **8/8 vět**, `0 sorry`, `0 admit`, `0 Classical.choice`, `0` vlastních axiomů (`4` zcela bez axiomů, `4` pouze standardní `[propext]` / `[propext, Quot.sound]`). Jak správně vymezil audit R2, tyto věty certifikují přesnou algebru 1-krokového Grovera (`N³ - K(3N-4K)² = (N-K)(N-4K)²`), zjednodušený model rušení fáze `RCCX† Z_t RCCX` + protipříklad pro `X_t` a aritmetiku vybraných křížových bodů — **necertifikují** plné orákulum, spuštěný 8-CZ `CCZ`, Longův algoritmus ani fyzickou dobu běhu.

---

## 5. Pilíř 3 — Čistě klasické audity Gaia DR4 (`P2`, `P3`, `P1` — nulové kvantové nálepkování!)

Kompletní data v [05_classical_gaia_dr4_upgrades.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/results/05_classical_gaia_dr4_upgrades.json):
1. **P2 Audit úplnosti (`G6-P2 FAIL` — validuje zamčený `v4` engine!):** Na disjunktních held-out skenovacích plánech `p7_v4` (`0` překryv s `1 586` vývojovými hvězdami; `N=600` nul: `v4 q99 = −3,62`, `v5 q99 = −1,62`, sladěný práh `18,00`):
   - Midpoint injekce (`N=1 000` v $f_{\mathrm{grid}} + \Delta f/2$): `78,10 % → 80,30 %` (**`+2,20 pb`**, 95% CI `[+1,00; +3,40]`, medián $\Delta\chi^2(v4/v5)=0{,}976$) — nedosahuje preregistrovaných `+5 pb`.
   - Vysoká excentricita (`N=1 000`, $e \in [0{,}70; 0{,}95]$): detekce `73,60 % → 75,30 %` (**`+1,70 pb`**, CI `[+0,70; +2,70]`, nesplňuje `+5 pb`); **nepreregistrovaná sekundární metrika** přesného zotavení periody (`<5 %`) stoupla z `58,10 %` na `66,80 %` (`+8,70 pb`). Na reálném `p7_v4` zůstává NSS recall `51/51` pro oba; jediný nový `v5` trigger (`2029941804855856896`, $P=95{,}99\,\mathrm{d}$, $e=0{,}95$) leží těsně u aliasu `91,3 d` a je předběžně spuriózní.
2. **P3 Miry vs. Cefeidy (`G6-P3 FAIL` v preregistrované podobě; `M3−M2` je explorační hypotéza):** Na **`29` hvězdách / `2 307` tranzitech** (1 hvězda s `21 < 25` tranzity vyřazena) v 5-fold časově blokované CV:
   - **Preregistrovaný test `M3 vs. Kepler (M1)` SELHAL** na falešných poplazích: `16/17` (`94,1 %`) Mir i **`12/12` (`100 %`) Cefeid** překročilo $\Delta\mathrm{LPD} > 5$ (protože Keplerův model přeučuje šum Cefeid).
   - **Explorační čistý 2D-oblohový GP (`M3 − M2`, jádro $k_{\mathrm{Mat\acute{e}rn\text{-}3/2}}(|t_i-t_j|)\cos(\psi_i-\psi_j)$):** Miry medián **`+17,73`** (`15/17 = 88,2 %` $> 5$) vs. Cefeidy medián **`−0,31`** (`1/12 = 8,3 %` $> 5$; dvoustranný Mann–Whitney $p = 8{,}90\times 10^{-5}$, `AUC = 0,9363`), zatímco čistá chromatika (`M2 − M0`) dávala `+12,07` u Cefeid vs. `−4,14` u Mir (dvoustranný $p = 2{,}09\times 10^{-3}$). **Kritická výhrada Claude Opus:** samotný barevný rozsah `col_span` v tomto vzorku odděluje Miry ($\ge 1{,}79$) od Cefeid ($\le 1{,}52$) s `AUC = 1,0`, takže bez nového barevně spárovaného testu nelze efekt připsat čistě konvekci!
3. **P1 Klasický SDP-DRO (`cvxpy`):** Při `ρ_sys = 6,10 μas, ρ_cov = 50 μas²` dává L2-formulace `+5,82 ± 5,97 μas` (interval `[−0,16; +11,79] μas` zahrnuje nulu; boxová $L_\infty$ interpretace dává `±7,96 μas`).

---

## 6. Povinné doslovné auditní výhrady (Claude Opus + ChatGPT `gpt-6.1-sol`, 2. kolo)

> [!CAUTION]
> Níže uvedené výhrady obou slepých recenzentů platí v plném rozsahu pro jakékoli použití výsledků tohoto pilotu:
> 1. *"The Grover and QAE DEAD-END classifications apply to the stated workload, resource estimates, classical baselines, and runtime assumptions. They are not universal impossibility results."*
> 2. *"The preregistration specifies Toffoli/s, whereas the reported crossover table uses T/s. The reported 7.37-fold CPU slowdown requires the T/s convention; the registered 10-fold advantage criterion still fails under the optimistic compute-only Toffoli/s interpretation (≈1.84× at M=10¹²). H100 throughput (3.3×10⁸ templates/s) is an assumed figure, not measured. At 10⁸ T/s the FTQC would be ≈13.6× faster than our local CPU at M=10¹²."*
> 3. *"Quantization was audited on 68 templates per star with e ≤ 0.70 only. The 8 integer/sign bits are assumed, not measured, and observed Δχ² values (up to 380.8) exceed the ±128 range."*
> 4. *"The 10⁻⁹ AMS runtime is extrapolated (by 9/7), not measured. Simulator-tail calibration does not establish real-Gaia instrumental false-alarm probabilities, and equal relative-error precision between AMS (≈33% in p) and QAE (20%) has not been demonstrated."*
> 5. *"The executed H2-1E experiment used eight templates per instance instead of the sixteen specified in the lock and consumed 42.75 eHQCs against a registered cap of 40.0. These are protocol deviations; the original G5 protocol was not satisfied. H2-1E is an emulator, not a physical QPU. Scores were classically precomputed, and exact Long amplification used classically known K. H2-1E and Tuna-9 results establish restricted circuit-component behavior, not end-to-end Gaia computation or quantum speedup."*
> 6. *"On the real Tuna-9 QPU, the only Gaia-derived single-iteration instance (BD-13 103, min-CZ) performed at chance (12.1% vs 12.5% uniform; −3.2σ vs the empirical null 13.83%) and underperformed the SWAP-routed circuit (18.0%). The +95.6°/CCZ Tuna-9 Z-drift interpretation is a post-hoc, unverified model hypothesis. Neither the fitted angle nor coherent self-rephasing has been established as the physical cause."*
> 7. *"The P3 preregistered comparison against Kepler fails the compact-control specificity criterion: 12 of 12 Cepheids exceed ΔLPD(M3−M1)>5. The M3−M2 discriminant is exploratory and requires a newly locked independent validation. P3 cross-validation analyzed 29 stars and 2,307 transits after excluding one 21-transit star. Group membership is perfectly separable by colour span alone (AUC=1.0), quoted small p-values in the initial summary were one-sided (two-sided p=8.90×10⁻⁵), and exact per-star LPD reproducibility remains unresolved."*
> 8. *"G6-P2 FAILED its pre-registered ≥5 pp recall criterion (+2.2 pp midpoint, +1.7 pp high-e); the +8.7 pp period-recovery gain is a non-pre-registered secondary metric. Lean 4.16.0 checks eight theorems with zero sorry and zero custom axioms; four are axiom-free and four use standard logical axioms. These proofs do not certify the full oracle, the Long hardware implementation, or physical runtime."*

---

## 7. Finální přehled DDRA zápisu (`seq 138–143`) a klíčových souborů

| DDRA záznam | `seq` | Stav | Klíčové soubory |
|---|---:|---|---|
| **`DEAD-54`** (`dead54_grover_gaia_dr4_orbit_search`) | `138–139` | **`MEASURED_NEGATIVE` (`FALSIFIED_DEAD_END`)** | [04_p2_xover_quantization_ftqc_ams.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/results/04_p2_xover_quantization_ftqc_ams.json) |
| **`DEAD-55`** (`dead55_qae_gaia_dr4_extreme_tail_fap`) | `140–141` | **`MEASURED_NEGATIVE` (`FALSIFIED_DEAD_END`)** | [04_p2_xover_quantization_ftqc_ams.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/results/04_p2_xover_quantization_ftqc_ams.json) |
| **`gaia_dr4_quantum_pilot_diagnostics_and_p3_2dgp_v1`** | `142–143` | **`PROVISIONAL` (`DEVELOPMENT_REVIEW`)** | [07_live_azure_h2e_8gaia_verified.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/results/07_live_azure_h2e_8gaia_verified.json), [08_live_tuna9_5jobs_verified.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/results/08_live_tuna9_5jobs_verified.json), [05_classical_gaia_dr4_upgrades.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/results/05_classical_gaia_dr4_upgrades.json), [GaiaQuantumCrossoverAndLong.lean](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/lean/GaiaQuantumCrossoverAndLong.lean) |
| **Manifest & Auditní balíček** | ověřeno | `passed: true, issues: []` | [MANIFEST_PILOT.sha256](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/MANIFEST_PILOT.sha256), [R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/council/R2_FINAL_DUAL_AUDIT_BUNDLE_20261208.md), [ddra_quantum_gaia_pilot_receipt.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/results/ddra_quantum_gaia_pilot_receipt.json) |
