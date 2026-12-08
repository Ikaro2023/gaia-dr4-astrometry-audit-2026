# Kompletní ověření 3 radikálních metod pro Gaia DR4 (DDRA + slepé duální porady R1/R2 + empirika + Qiskit Aer + Lean 4.16.0)

> [!IMPORTANT]
> **Hlavní verdikt bez jakéhokoli hypu:** Žádná ze tří navržených radikálních metod **neprokazuje praktickou kvantovou výhodu** na archivovaných tabulkách Gaia DR4 (všechny 3 kvantové nároky byly falzifikovány nebo neprokázány a zapsány jako `DEAD-END` do kryptografického DDRA ledgeru). **Dvě ryze klasické metody však prošly empirickým ověřením, slepým R2 auditem i kompletní P0/P1 nápravou** a přinášejí reálnou vědeckou a výpočetní hodnotu přímo pro Gaia DR4 (`PROVISIONAL` v DDRA).

---

## Souhrnná matice výsledků po slepém R1 + R2 auditu a P0/P1 remediaci

| Metoda | Kvantový verdikt | Klasický přeživší přínos | DDRA záznam (`seq`) |
|---|---|---|---|
| **#1 Phase-Compiled LCU/QSP** vs **Exact-$G(\omega)$ Schur-NUFFT** | **`DEAD-END`** (architektura falzifikována v G1.1, G1.2, G1.5: $M^* \sim 5.2\times 10^{14}$) | **Ověřený klasický upgrade (`PROVISIONAL`):** 19-kanálový Type-1 NUFFT se Schur-komplementem (`3.88×` rychlejší už při $M=2048$, `308k–404k freqs/s` na CPU, median rel. chyba `3.6e-13–5.4e-13`) | `seq 144–145` (klasický), `seq 148` (`DEAD-END`) |
| **#2 AC-SQD** (magnetičtí bílí trpaslíci) vs **Selected-CI (`CIPSI`)** | **`DEAD-END`** (AC vazba = fyzikální chyba kategorie + `0/19` DR4 WD nepřekoná `0.05 dex`; SQD prohrává proti klasickému Selected-CI `1.7×–3.9×`) | **Fyzikální/SW validace komplexního GIAO:** London GIAO invariance `1.78e-14 Ha` (vs `1.07e-2 Ha` bez GIAO), přesný singlet–triplet přechod $B_c = 683.93\text{ MG}$ (certifikováno $\langle S^2\rangle = 0$ a $2$) | `seq 149` (`DEAD-END`) |
| **#3 HodgeRank + L1 LAD** (dříve *AstroQEC*) & **reálné DR4 QSO $V(\theta)$** | **`DEAD-END` (literární)** pro 110D `ap_xp` QTDA (Berry et al. 2024); grafová metoda je **100% klasická** (HodgeRank 2011 + L1 LP) | **Ověřená klasická diagnostika (`PROVISIONAL`):** odhaluje v reálném `ZP-v5` konektivitu $\lambda=2$ a úzká hrdla `h=0.997` (QSO) / `0.988` (BrightWB); měří reálnou 12-pix DR4 QSO $V(\theta)$ správným delete-region jackknifem; na $K_6$ ($\lambda=5$) `L1` poráží 1-pass `L2` o `+43.3 pp` a sekvenční `L2` o `+1.8 pp` | `seq 146–147` (klasický), `seq 150` (`DEAD-END`) |

---

## 1. Metoda #1: Phase-Compiled LCU/QSP vs klasický Exact-$G(\omega)$ Schur-NUFFT

![Method 1 Audit](/C:/Users/OFFICE3/.gemini/antigravity/brain/f41be9d4-5fce-4906-8e25-40209f8b5459/fig1_method1_lcu_qsp_vs_schur_nufft.png)

- **G1.1 (Kapteynova řada $H(e)$):** Tvrzení *„$H=8$ stačí do $e=0.85$“* **falzifikováno**. Na testované mřížce vyhovuje $H=8$ hranici `1e-3` jen pro $e \le 0.30$ (`max_err = 3.69e-5`); pro $e = 0.50$ je nutné $H = 16$, pro $e = 0.70$ $H = 32$, pro $e = 0.80$ $H = 64$ (chyba při $H=8$ je `6.85%`) a pro $e = 0.95$ $H = 256$ (`21.1%`).
- **G1.2 (Podmíněnost $G(\omega)$ na 3 reálných hvězdách z Gaia DR4):** **Zabito 3/3** — `BD-13 103` ($\kappa_{\max}=801.0$, chyba $|F|^2$ `26.1%`), `TYC 2694` ($\kappa_{\max}=99.0$, `12.7%`), `P7 Null 0` ($\kappa_{\max}=200.5$, `15.6%`). Čistá LCU faktorizace bez inverze $G(\omega)^{-1}$ selhává.
- **G1.3 (10-qubitový Qiskit Aer signed-LCU unit-test):** [03b_verify_method1_aer_signed_lcu.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_radical_methods_20261208/scripts/03b_verify_method1_aer_signed_lcu.py) reprodukuje ideální statevector $F(\omega_j)/\|y\|_1$ na reálných reziduích `BD-13 103` (`29/41` záporných) s chybou **`1.50e-14`** ($\alpha = 5.144$); vynechání znamének rozbije blokové kódování s chybou `0.806`.
- **G1.4 & R2 remediace (`03c`):** Klasický 19-kanálový Type-1 NUFFT se Schur-komplementem (navazující na Press & Rybicki 1989, Leroy 2012, `nifty-ls`/FINUFFT 2024) dosahuje na neregularizovaném (`reg=0`) řešení pro `BD-13 103` ($M=2048$) mediánové per-frekvenční relativní chyby **`3.74e-13`** ($v$), **`3.59e-13`** ($G$) a **`5.42e-13`** ($\Delta\chi^2$) při `99.95%` dobře podmíněných frekvencí ($\kappa < 10^4$; nejnižší frekvence $f_1$ má $\kappa = 1.2\times 10^5$ vlivem kolinearity s akcelerační bází). V 10 opakovaných zahřátých CPU bězích je **`3.88×` rychlejší** než přímý WLS při $M=2048$ (`3.87 ms` vs `15.01 ms`), **`404,487 freqs/s`** při $M=16,384$ a **`307,591 freqs/s`** (IQR `22.4 ms`) při $M=262,144$.
- **G1.5 (Self-konzistentní podmíněná projekce $M^*$):** Při $q(M)=\lceil\log_2 M\rceil$ a log-$M$ CPU škálování vychází podmíněný práh **`M* ~ 5.22 × 10^14`** ($q = 49$ bitů) — jasný `DEAD-END` navržené LCU/QSP architektury.

---

## 2. Metoda #2: AC-SQD vs deterministické klasické Selected-CI (`CIPSI`)

![Method 2 Audit](/C:/Users/OFFICE3/.gemini/antigravity/brain/f41be9d4-5fce-4906-8e25-40209f8b5459/fig2_method2_magnetic_sqd_vs_hci.png)

- **G2.3 (Fyzikální i empirická falzifikace „AC“ vazby, [05a_verify_method2_wd_ac_bounds.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_radical_methods_20261208/scripts/05a_verify_method2_wd_ac_bounds.py)):** Hmotnost $M$ a $\log g$ nevstupují do elektronového hamiltoniánu $H(B)$. Na všech 19 reálných `<10 pc` bílých trpaslících z Gaia DR4 (`step4a_nsd19_wd_full_eos_audit.parquet`, Nauenbergova EOS) nepřekoná **`0/19`** standardní spektroskopicko-fotometrickou přesnost `0.05 dex` (`van Maanen 2`: `0.086 dex`; magnetický `LAWD 96`: `0.313 dex`; publikovaný mikročočkový `LAWD 37`: `0.136 dex`; `Stein 2051 B`: `0.079 dex`).
- **G2.4, Gate 6 & R2 remediace ([05b_verify_method2_complex_sqd_vs_hci.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_radical_methods_20261208/scripts/05b_verify_method2_complex_sqd_vs_hci.py), [05c_remediate_method2_p1.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_radical_methods_20261208/scripts/05c_remediate_method2_p1.py)):** Na symetricky rozbité 2D 4-elektronové molekule s přesnými London GIAO orbitály (12q $D=225/120$ a 16q $D=784$):
  - Pre-symetrizační hermitovskost $\le 5.83\times 10^{-14}\text{ Ha}$, výrazné imaginární členy $\max|\operatorname{Im} H| = 0.168\text{ Ha}$ (12q) / $0.408\text{ Ha}$ (16q) a korelační rozdíl `E_min_diag_1bMO - E_FCI = 0.45–0.48 Ha`.
  - **Přesná London GIAO gauge-origin invariance** při posunu $(0,0)\to(1.4,-0.9)\ a_0$ na $500\text{ MG}$: **`1.78e-14 Ha`** (PASS $\le 10^{-7}\text{ Ha}$) oproti rozbitému naivnímu non-GIAO **`1.07e-2 Ha`**.
  - **Brentovou metodou přesně rozlišený singlet–triplet přechod** při **`B_c = 683.926 MG`** s přesnou certifikací celkového spinu $\langle S^2 \rangle = 0.000000$ ($S_z=0$) a $2.000000$ ($S_z=-1$) napříč $0\text{–}1000\text{ MG}$.
- **G2.5 / Gate 8 (Srovnání komplexního SQD proti deterministickému Epstein–Nesbet Selected-CI):** I když Qiskit Aer SQD dostal **plné přesné FCI amplitudy** (nulová chyba ansatzu) a FCI-informované zotavení konfigurací, na 16q ($D=784$, `f=10%`, $K=78$) klasické Selected-CI (`5.30e-3 Ha = 1,163 cm⁻¹`) poráží ideální FCI-oracle SQD (`9.31e-3 Ha`, `1.76×` horší), bezšumové Aer SQD (`9.09e-3 Ha`, `1.72×` horší) i zašuměné 1-vrstvé Aer SQD (`p=1e-3` [5 seeds]: `1.20e-2 Ha` [`2.3×`], `p=1e-2` [5 seeds]: `2.09e-2 Ha` [`3.9×`]). Rozsah `DEAD-END`: empirická nevýhoda na testovaných 2D benchmarcích $D \le 784$.

---

## 3. Metoda #3: Klasický HodgeRank + L1 LAD audit kalibračních grafů & reálná DR4 QSO $V(\theta)$

![Method 3 Audit](/C:/Users/OFFICE3/.gemini/antigravity/brain/f41be9d4-5fce-4906-8e25-40209f8b5459/fig3_method3_astroqec_and_dr4_qso_vtheta.png)

- **G3.4 & R2 P0-1/P0-2 náprava ([04b_remediate_method3_p0_p1.py](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_radical_methods_20261208/scripts/04b_remediate_method3_p0_p1.py)):** Na `58,371` čistých Gaia DR4 QSO napříč **12 disjunktními HEALPix bázovými pixely** (`base_pix 0..11`, správný delete-region jackknife vyřazující oba koncové body páru a přepočítávající $\mu^{(-k)}$):
  - **Pooled $<0.5^\circ$ (`45,982` párů):** $V = -134.84 \pm 187.33\ \mu\text{as}^2$ (správný 12-pix JK SE oproti naivnímu `se_indep = 79.02`); **95% 1-stranný UL `= 173.30 μas²`** ($\sqrt{V} = 13.16\ \mu\text{as}$) — **NEVYLUČUJE** maloměřítkovou EDR3 varianci $100\ \mu\text{as}^2$ pod $0.5^\circ$!
  - **Pooled $<1.0^\circ$ (`184,215` párů):** $V = -73.51 \pm 61.59\ \mu\text{as}^2$; **95% 1-stranný UL `= 27.80 μas²`** ($\sqrt{V} = 5.27\ \mu\text{as}$), což na škále $1^\circ$ EDR3 floor vylučuje.
  - **Ilustrativní matice citlivosti `Z2`** (nikoli empirický důkaz uvolnění!): při plném společném odečtu v rámci pole ($\rho = 1.0$) zůstává `Z2 = -2.66σ`; při `10%` neodečteném zbytkovém flooru ($\rho = 0.9$) z `<0.5°` UL klesá na `-1.90σ`.
- **G3.1 & G3.2 (Audit reálného grafu Gaia DR4 `ZP-v5`):** `||Hodge - GLS|| = 8.9e-16`, `||CB|| = 8.3e-16`. Reálný graf `ZP-v5` má konektivitu **$\lambda(G) = 2$** (`3` kolineární sloupce syndromu) a extrémní úzká hrdla na `e0_QSO_12pix` (`h = 0.997`) a `e5_BrightWB_step` (`h = 0.988`); hlavní napětí ($Q = 10.93$, $\text{dof}=4$) lokalizují `L2` (`3.03σ`) i `L1` (`2.79`) na `e2_LMC_New_MS`.
- **G3.3 & G3.5 po R2 P1-3 nápravě (`N=900` & `N=1,000` spárovaných běhů):**
  - Pro 1 zkorumpovanou hranu na $K_{3,3}$ (`N=900` spárovaných): standardizované `L2` statisticky průkazně poráží `L1` o `+2.22` až `+3.11 pp` (95% CI striktně $>0$).
  - Pro 2 sousední stejně-znaménkové zkorumpované hrany (`12 μas`) na $K_6$ ($\lambda=5$, `N=1,000` spárovaných): jednorázové `L1 LAD` dosahuje **`98.2%`**, čímž drtí 1-průchodové `L2` (`54.9%`, **`+43.3 pp`**, CI `[40.2, 46.4]`) a statisticky průkazně překonává i silnější **iterativní sekvenční mazání `L2`** (`96.4%`, **`+1.8 pp`**, CI `[0.5, 3.1]`). Na $K_{3,3}$ ($\lambda=3$, porušení $2k<\lambda$) padají všechny metody k `~0%`.

---

## 4. Formální důkazy v Lean 4.16.0 (poctivě ohraničený rozsah)

Soubor [RadicalMethodsTheorems.lean](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_radical_methods_20261208/lean/RadicalMethodsTheorems.lean) kompiluje s `EXIT 0`, **`0 sorry`**, **`0 Classical.choice`**, **`0` vlastních axiomů** (ověřený log [05c_lean4_axiom_audit.txt](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_radical_methods_20261208/results/05c_lean4_axiom_audit.txt), pouze standardní `[propext, Quot.sound]` nebo bez axiomů):
1. `cycle_gauge_invariance`: celočíselná maticová identita $CB = 0 \implies C(A + B\chi) = CA$.
2. `k4_exact_CB_zero` & `k4_unique_single_edge_identifiable`: konkrétní konečný certifikát pro $K_4$ (jednoznačná bezšumová celočíselná identifikace 1 hrany přes nenulové $2\times 2$ minory; obecná věta $2k < \lambda$ není formalizována).
3. `ring4_exact_CB_zero` & `ring4_counterexample_not_identifiable`: protipříklad pro 4-cyklus $C_4$ ($\lambda = 2$).
4. `lcu_cauchy_schwarz_alpha_bound`: celočíselná Cauchyho–Schwarzova nerovnost $(\sum |y_i|)^2 \le n \sum y_i^2$ (krok dělení / $\sqrt{n}$ nad $\mathbb{R}$ není formalizován).
5. `phase_bit_decomposition_additive`: celočíselná binární expanze (bez komplexních exponenciál a syntézy hradel).
6. `sqd_rayleigh_ritz_lower_bound` & `sqd_nested_subspace_monotone`: abstraktní uspořádací lemata monotonie nad předpokládanou dolní mezí (neformalizují komplexně-hermitovskou spektrální teorii).

---

## 5. Kryptografický zápis do DDRA a auditní balík

- **Neměnný duální auditní + remediační balík:** [RADICAL_METHODS_DUAL_AUDIT_AND_REMEDIATION_BUNDLE_20261208.md](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_radical_methods_20261208/council/RADICAL_METHODS_DUAL_AUDIT_AND_REMEDIATION_BUNDLE_20261208.md) (`SHA-256 = 902333d3980de0d0...a35ca6093`)
- **DDRA Ledger Receipt:** [08_ddra_radical_methods_receipt.json](file:///C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_radical_methods_20261208/results/08_ddra_radical_methods_receipt.json)
  - Přidáno 7 řetězených záznamů: **`seq 144..150`** (`prev_seq = 143` $\to$ `new_seq = 150`)
  - `ddra feedback verify`: **`passed: true, entries: 150, issues: []`** (`chain_head = 6b6df22c2bc63bb9eb0c1b294c2607ab35fe248ed00c872932b8fff5cd44dc6d`)
