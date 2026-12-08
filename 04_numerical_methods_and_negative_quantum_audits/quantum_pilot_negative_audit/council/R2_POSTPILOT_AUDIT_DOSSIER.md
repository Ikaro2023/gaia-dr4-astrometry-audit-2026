# Round 2 Strictly Blind Post-Pilot Adversarial Audit Dossier: Gaia DR4 × Quantum Pilot

**Date:** 2026-12-08  
**Project Directory:** `C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208`  
**Pre-Registration Lock (`SHA-256 = 2e51f10b...c4e`):** `pre_registration/PILOT_PREREGISTRATION_LOCK.json`

## 1. Summary of Executed Pilot Across All 6 Pre-Registered Gates (G1–G6)

### Pillar 1 — FTQC Resource, Quantization & Crossover Audit (`results/04_p2_xover_quantization_ftqc_ams.json`)
- **Gate G1 (Kepler Solver & Bit-Width Sweep on 4 Real Gaia DR4 Stars):**
  - Safeguarded Halley Kepler solver achieves max residual `<= 8.48e-14 rad` up to `e = 0.98` (vs frozen 5-step Newton: `4.19e-6 rad` at `e=0.95`, `1.16e-3 rad` at `e=0.98`).
  - Empirical fixed-point sweep `b_frac ∈ {8, 12, 16, 20, 24, 28, 32}` across `BD-13 103 (n=41)`, `TYC 2694-66-1 (n=108)`, `V* DL Del (n=81)`, `P7_Null_0 (n=109)`:
    - Minimum fractional bit-width passing `max |Δ(Δχ²)| <= 0.01`, 100% argmax agreement, and `0` threshold disagreements across all 4 stars: **`b_frac* = 20` (`b_total* = 28 bits` including 8 integer/sign bits)**. (`b=16` fails on `TYC 2694` `0.0130` and `DL Del` `0.0170`.)
- **Gate G3 (Grover / Dürr–Høyer FTQC Crossover — `DEAD-END` CONFIRMED):**
  - **Measured classical throughput on single local CPU (no GPU!):** PyTorch CPU **`433,689 templates/s`** (NumPy CPU `88,463 templates/s`) on real `BD-13 103` (`n=41`).
  - **Compiled reversible FTQC oracle (`b=28`, `n=41`):** `5.41M` Toffolis (compute) = **`21.63M T-gates`** (Gidney 4-T optimistic) / **`43.26M T-gates`** (coherent 8-T), `2,896` logical qubits streaming. For `n=109` (`I7_P7_Null_0`): **`56.80M T-gates`** (Gidney) / `113.60M` (coherent).
  - **Measured crossover $M^*_{\rm any}$ (exact asymptotic Find-Any $\pi/4$):**
    - At optimistic `10^6 T/s`: vs local CPU `M* = 5.43e13` (FTQC **`7.37×` slower** even at `M=10^12`, `7,370×` slower at `M=10^6`); vs single H100 GPU (`3.3e8/s`): **`M* = 3.14e19`** (FTQC **`5,610×` slower** at `M=10^12`, `5.61e6×` slower at `M=10^6`).
    - At Babbush `10^4 T/s`: vs H100 `M* = 3.14e23`. Even at absurd `10^8 T/s`: vs H100 `M* = 3.14e15` (`56×` slower at `M=10^12`).
  - **Verdict:** **`DEAD-END` (`Grover/Dürr–Høyer Gaia DR4 Orbit Search`)** confirmed!
- **Gate G4 (QAE Extreme-Tail FAP vs Measured Classical Adaptive Multilevel Splitting — `DEAD-END` CONFIRMED):**
  - Real classical **Adaptive Multilevel Splitting (AMS)** with exact Gaussian-invariant pCN kernel on `BD-13 103`'s real scan schedule (`M=300` freqs): **`0.23 s/rep`** down to `p_sim = 10^-7` (`dchi2 = 49.28 ± 0.72` across 5 reps; validated at `p = 10^-3` vs `20,000` direct MC: `29.39` vs `29.11 ± 0.39`).
  - FTQC QAE (`10^6 T/s`, `delta=0.2`): circular-only **`3.43e7×` slower** at `10^-7`; nested eccentric **`1.48e8×` slower (`1.1 years` vs `0.23 s`)** at `10^-7` and **`1.15e9×` slower (`10.9 years` vs `0.30 s`)** at `10^-9`!
  - **Verdict:** **`DEAD-END` (`QAE Extreme-Tail FAP`)** confirmed! Explicit Gate 6 ceiling preserved: simulator tail $\ne$ real-Gaia instrumental tail!

### Pillar 2 — Hardware & Formal Methods Pilot (`07_live_azure_h2e_8gaia_verified.json`, `08_live_tuna9_5jobs_verified.json`, `lean/GaiaQuantumCrossoverAndLong.lean`)
- **Gate G2 (Zero-Hype Prepaid-QROM Disclosure):** Strictly disclosed everywhere — 8-band 3-bit scores were classically precomputed; hardware experiments benchmark reversible QROM + in-circuit integer threshold comparator + phase-matched Long amplification + linear-chain `CCZ` noise/drift, **NOT end-to-end Gaia speedup**.
- **Gate G5A — Azure Quantum `quantinuum.sim.h2-1e` (Official 56Q Trapped-Ion Physical Noise Emulator — EMULATOR, NOT real QPU!):**
  - 8 frozen real Gaia DR4 stars mapped to 8 frequency bands (`3 addr + 3 score + 1 anc = 7Q/star`), universal non-cherry-picked `tau = 6/7` (`s >= 6 <=> s[2] AND s[1]` in-circuit comparator + complete ANF QROM uncompute; all 8 ideal statevectors verified `< 1.1e-14` error, `< 1e-30` leakage!).
  - Executed as 3 parallel jobs (`B1=c7843ff4` 14Q `11.53 eHQC`, `B2=7df3c53d` 21Q `15.90 eHQC`, `B3=7e823c5f` 21Q `15.32 eHQC`; 24 shots each = 192 star-shots; `$0.00 USD` from free starter credits; **transparent budget disclosure: actual `42.75 eHQCs` exceeded our soft `40.0` planning cap by `+2.75 eHQCs` due to Quantinuum native ZZ transpilation!**):
  - **Results:** **`8/8` stars positive gain** (`+20.8 pp` to `+70.8 pp`), aggregate **`165/192 = 85.94%`** vs `31.25%` uniform (**`+54.69 pp`**, Wilson 95% CI `[+49.06, +58.90] pp`, matching 10k-shot Aer H2-1 noise model `86.88%` to `0.94 pp`!).
  - Exact phase-matched **Long amplification (`arXiv:2603.17698`)** rescued `I1_BD13_103_SB` (`K=6/8`, where standard Grover suffers 100% souffle collapse `0.000`) to **`23/24 = 95.8%`**, `I5_P7_NSS_0` (`K=4/8`, Grover `50%`) to **`21/24 = 87.5%`**, and `I8_P7_Null_1` (`K=3/8`) to **`24/24 = 100.0%`**.
  - **Verdict:** **PASS Gate G5 (restricted prepaid-QROM+comparator hardware-methodology benchmark; ZERO speedup claim)**.
- **Gate G5B — LIVE Real 9-Qubit Superconducting QPU QuTech Delft `Tuna-9` (`40,960` raw shots, 0% postselection, `$0.00`):**
  - BFS proved exact minimum linear-chain `CCZ` on `q[1]—q[4]—q[6]` is **`8 CZ`** (`flip_t=±1` invariant to `2.2e-16`), beating Qiskit `opt=1` (`9 CZ`) and SWAP-routed Barenco (`12 CZ`).
  - 5 completed live jobs (`1810309`, `1810312`, `1810320`, `1810329`, `1810346`, 8,192 shots each):
    - `01_uniform_null (0 CZ)`: `13.83% ± 0.38%` (ideal `12.5%`).
    - `05_k2of8_exact100_mincz (9 CZ, Lean-4 K=2/8 witness)`: **`73.33% ± 0.49%` (`+101.0σ` over `25%`!)**.
    - `02_bd13_g1_mincz (16 CZ)`: `12.13% ± 0.36%` (`P(q1=1) = 0.6400`), `03_swap_std (24 CZ)`: `18.04% ± 0.42%` (`+15.2σ`), `04_bd13_g2_mincz (32 CZ)`: **`29.47% ± 0.50%` (`+46.4σ`!)**.
    - Real-QPU physical diagnosis: quantitative coherent $Z$-drift fit **`+95.6°/CCZ` on unechoed leaf `q[1]`** (`SSE = 0.00554` across all 16 probs of Jobs `02`+`04`: predicts `0.1233` vs obs `0.1213` for `02`, and coherent self-rephasing `0.2764` vs obs `0.2947` for `04`!).
- **Lean 4.16.0 (`lean/GaiaQuantumCrossoverAndLong.lean`):** **`8/8` theorems `EXIT 0`, `0 sorry`, `0 Classical.choice`, `0` custom axioms** (4/8 zero axioms: exact 1-iter Grover deficit `N^3 - K(3N-4K)^2 = (N-K)(N-4K)^2`, exact `RCCX† Z_t RCCX = exact CCX Z_t CCX` + explicit `X_t` non-cancellation counterexample, certified local-CPU `>7×` & H100 `>5,600×` FTQC crossover inequalities!).

### Pillar 3 — STRICTLY CLASSICAL Gaia DR4 Upgrades (`results/05_classical_gaia_dr4_upgrades.json`, ZERO Quantum Labeling!)
- **P2 Completeness Audit (Held-out `p7_v4`, `0` overlap with `1,586` dev stars):**
  - Matched null calibration (`N=600` on real P7 schedules): `v4 q99 = -3.62` (`thr=16.0`, `0/600` FPR), `v5 q99 = -1.62` (`thr_matched = 18.00`, `0/600` FPR).
  - Grid-midpoint (`N=1,000` at `f_grid + df/2`): `v4 = 78.10%` vs `v5 = 80.30%` (**`+2.20 pp`**, 95% CI `[+1.00, +3.40]`, med `dchi2(v4/v5) = 0.976` -> below `+5 pp` G6 threshold; validates frozen `v4`!).
  - High-$e$ (`N=1,000`, `e ∈ [0.70, 0.95]`): detection `73.60% -> 75.30%` (**`+1.70 pp`**, CI `[+0.70, +2.70]`, below `+5 pp` for detection), **BUT exact `<5%` period recovery jumped `58.10% -> 66.80%` (`+8.70 pp`!)**.
  - Real held-out P7 scan (`543` blind + `85` NSS): NSS recall **`51/51` for both `v4` and `v5`**, blind triggers `7 -> 8` (1 new `v5`-only trigger `2029941804855856896` at `P=95.99 d, e=0.95` — flagged as near the `91.3 d ± 5%` scan-law alias!).
- **P3 Mira vs Compact Cepheid Separation (5-fold Contiguous Time-Blocked CV on `2,328` matched transits of `30` real stars, `N=17` Miras vs `N=12` Cepheids):**
  - Pure time-variable chromaticity (`M2 − M0`): **Cepheids `+12.07`** vs **Miras `−4.14`** ($p = 1.04 \times 10^{-3}$, ROC AUC `0.8431`).
  - Pure **2D-sky Matérn-3/2 stochastic convection GP (`M3 − M2`, exact kernel $k(|t_i-t_j|)\cos(\psi_i-\psi_j)$)**: **Miras `+17.73`** (IQR `[+8.51, +43.19]`, **`88.2%` (`15/17`) > 5**) vs **Cepheids `−0.31`** (IQR `[−1.36, +1.04]`, **`8.3%` (`1/12`) > 5**) — **Mann–Whitney $p = 4.45 \times 10^{-5}$, ROC AUC `= 0.9363`!! PASSES Gate G6!**
- **P1 Classical SDP-DRO (`cvxpy`):** Worst-case `ZP-v5` sensitivity interval widens from `+5.47 ± 3.56 μas` (nominal IVW) to **`+5.82 ± 5.97 μas`** (`H_0 = 74.86 ± 0.93 km/s/Mpc`) under `ρ_sys = 6.10 μas, ρ_cov = 50 μas²`.

## 2. Adversarial Audit Questions (Please Inspect Actual Files on Disk!)
1. **Verify numerical reproducibility & audit integrity:** Check `pre_registration/PILOT_PREREGISTRATION_LOCK.json`, `results/04_p2_xover_quantization_ftqc_ams.json`, `results/05_classical_gaia_dr4_upgrades.json`, `results/07_live_azure_h2e_8gaia_verified.json`, `results/08_live_tuna9_5jobs_verified.json`, and `lean/GaiaQuantumCrossoverAndLong.lean`. Are there any arithmetic, statistical, methodological, or claim-scope flaws?
2. **Audit Gate G2 / Zero-Hype compliance & minor deviations:** Specifically scrutinize: (a) the `+2.75 eHQC` (`42.75` vs `40.0` soft cap) overage on free Azure credits, (b) the transition from 16-template (4-bit) to 8-template (3-bit) QROM to fit H2-1E's eHQC budget (noting lock G5 said `n_templates_per_instance: 16`!), (c) the `Tuna-9` coherent `q[1]` `Z`-drift interpretation (post-hoc fit vs unverified hypothesis!), and (d) whether `P3` `M3 − M2` vs `M3 − M1` (`dlpd_m3_vs_m1` on Cepheids was `+48.61`!) represents a pre-registered gate change that must be disclosed honestly!
3. **Final DDRA Verdict:** Should we commit (i) **`DEAD-END` entries** for Grover Gaia orbit search & QAE extreme-tail FAP, (ii) **`PROVISIONAL` (`DEVELOPMENT_REVIEW`)** for the restricted H2-1E/Tuna-9 prepaid-QROM diagnostic & P3 2D-sky GP Mira discriminant? Provide exact mandatory caveats to include verbatim in our final report!
