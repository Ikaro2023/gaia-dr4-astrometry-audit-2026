# Round 2 adversarial referee report: Gaia DR4 × Quantum Pilot

**Scope.** I read the lock file, results 04, 05, 07 and 08, and the Lean file. To check specific claims I also grepped scripts `04`, `05b`, `06*`–`09`. I did not open `council/r2_*`, run any code, or compile the Lean file.

## Bottom line

- **Both DEAD-END verdicts stand**, but each needs corrections.
- **Two of the four "positive" headline results fail the gate as it was locked:**
  - **P3 (Mira GP):** it fails on the comparator that was pre-registered. It only passes because the comparator was switched after the results were seen.
  - **Tuna-9:** the one Gaia-derived single-iteration run on the real QPU did no better than random guessing.
- **The H2-1E result** is a modified Gate G5, not the locked G5. Two deviations: 8 templates instead of 16, and the eHQC cap was broken.

## A. Deviations from pre-registration (ranked)

| # | Deviation | Evidence on disk | Severity |
|---|---|---|---|
| 1 | **P3 comparator swapped from M3−M1 to M3−M2 after seeing results** | The lock's gate is `p3_min_mira_fraction_beating_kepler: 0.5` and `p3_max_compact_control_fp_rate: 0.1`, so the comparator is Kepler (M1). On M3−M1, Miras pass at 16/17 = 94.1%, but **Cepheids exceed 5 in 12/12 = 100%** (`frac_m3_beats_kepler_gt5: 1.0`), far above the 10% limit. **The locked P3 gate fails.** M3−M2 passes only narrowly: 1/12 = 8.3% (CEPH_72032 at +6.59). One more Cepheid over 5 would make it 16.7% and fail. | **Critical** |
| 2 | **H2-1E ran 8 templates per instance, not 16** | The lock says `n_templates_per_instance: 16`; 3-bit addresses were executed. The Lean docstring (l.5) and witnesses (l.105–112) still describe "K=4, N=16 on H2-1E", which is stale and inconsistent with what ran. | **High** |
| 3 | **eHQC cap broken, then relabelled "soft"** | The lock says `azure_ehqc_cap: 40.0` and "cap <= 40 eHQCs". Scripts `06b`, `06c`, `07` and `07b` all call it a "STRICT CAP" and say they are "strictly enforcing <= 40.0". The word "soft planning target" first appears in the archival script `07d` (l.92), after the spend. Also, `ehqc_before/after/spent` are hard-coded constants in `07d` (l.94), not live readings. The per-job sum 11.53 + 15.90 + 15.32 = 42.75 does check out. The claim that the cancelled 56Q job `e4a4c6a4` cost 0 eHQC has no supporting record in the archive. | **Medium**: a protocol breach, though the $0 cost cap was respected |
| 4 | **G3 used T/s where the lock specifies Toffoli/s** | The lock says `ftqc_toffoli_rates_hz`; the results use `T_rate_Hz` with T-counts of 4–8 T per Toffoli. At the locked 10⁶ **Toffoli**/s, the oracle takes 5.41 s, and the local-CPU ratio at M=10¹² is **1.84×, not 7.37×**. The quantum side is still slower, so the DEAD-END condition still holds. | Medium. Verdict unchanged, headline numbers inflated about 4× |
| 5 | **Tuna-9 Z-drift fit (+95.6°/CCZ, SSE 0.00554) is not reproducible** | These numbers appear in no results JSON and no analysis script. They exist only as a hard-coded figure title in `09_generate_pilot_figures.py:134,149`. The fit is in-sample: it is fitted to jobs 02+04 and then "predicts" the same 16 probabilities. | **High** |
| 6 | **P3 cohort shrank from 30 to 29 stars** | `n_matched_stars: 29`, caused by an unregistered `len(g) < 25` cut (`05b:206`). The per-star `n_tr` values sum to **2,307**, not the 2,328 claimed in the dossier. | Medium |
| 7 | **G4 p=10⁻⁹ AMS time is extrapolated but labelled "measured"** | `04:591–592` computes `t_ams = t(1e-7) × log(p)/log(1e-7)`, yet stores it as `t_classical_AMS_measured_s`. | Medium. Verdict unchanged |
| 8 | **P2 passed on a metric that wasn't registered** | The registered metric is recall gain ≥ 5 pp. It failed on both arms (+2.2 and +1.7 pp). The +8.7 pp period-recovery figure is a post-hoc secondary metric with no confidence interval. | Medium (framing) |

## B. Other substantive flaws

**G1 (quantization)**
- Each star was tested on only **68 templates**: 16 frequencies × e ∈ {0.25, 0.70} × 2 phases, plus the peak.
- No eccentricity above 0.70 was tested, even though the Kepler audit claims coverage up to e=0.98.
- `b_total = b_frac + 8` is an assumption (`04:224`, "up to ~128"), not a measurement. `ref_max_dchi2` reaches 380.8 (TYC) and 202.7 (BD-13), both beyond the ±128 range of 8 integer/sign bits. If any accumulator holds Δχ²-scale values, it overflows. The 28-bit figure and the T-counts that depend on it are unverified.

**G3 (crossover)**
- The H100 throughput (3.3×10⁸ templates/s) is **assumed, not measured**, so "measured crossover vs H100" is wrong.
- The dossier leaves out that at 10⁸ T/s the FTQC beats the **local CPU 13.6×** at M=10¹² (ratio 0.0737). It cites only the H100 comparison for the extreme clock speed.
- The verdict still holds because the dead-end condition is tied to 10⁶ Toffoli/s.

**G4 (AMS vs QAE)**
- The precisions don't match. The AMS quantile standard deviation is 0.72 Δχ². The empirical tail slope is about 0.46 in ln p per unit Δχ², so that is roughly **33% relative error in p**, against QAE's δ=0.2.
- AMS used only M=300 frequencies.
- The QAE margin is about 10⁸×, so neither issue changes the verdict.

**H2-1E**
- This is an emulator, with 24 shots per star.
- "Gain over uniform" is a weak null. Against ideal (0.918) the observed rate is 0.859, a 5.9 pp shortfall.
- Exact Long phase-matching **requires K in advance**. K comes from the classically precomputed scores, so this belongs in the G2 disclosure.
- The K=6/8 "rescue from Grover collapse" compares against a Grover run that was never executed. Blind random guessing already gets 75%.
- I2 is a scan-law alias, and amplifying it shows the circuit amplifies whatever the QROM marks.
- I verified the hit counts for I1, I5 and I8, and the aggregate Wilson interval [0.4906, 0.589].

**Tuna-9**
- **Job 02, the BD-13 single-iteration run with minimum-CZ compilation (the only Gaia-derived single-iteration instance), failed.** It hit 12.13% against 12.5% uniform. Against the empirical null of 13.83% from job 01, that is about **−3.2σ**, and the most frequent outcome was the wrong state (1).
- The minimum-CZ circuit (16 CZ, 12.1%) **did worse than** the SWAP-routed circuit (24 CZ, 18.0%). On this hardware that contradicts the claim that minimum-CZ compilation helps.
- The null run is itself biased: +3.6σ, with marginals falling monotonically from 0.138 to 0.112. So all z-scores against 0.125 are inflated. Against the empirical null: job 03 is about +7.3σ (not 15.2σ) and job 04 about +24.7σ (not 46.4σ).
- A coherent error of 95.6° per CCZ is implausibly large for a calibrated device. A phase-convention or compilation bug in the minimum-CZ CCZ fits the data equally well, and would also explain why minimum-CZ lost to SWAP.
- Job 05 is a synthetic K=2/8 instance, not Gaia data.

**P3 (Mira vs Cepheid)**
- `col_span` **separates the two groups perfectly**: the lowest Mira is 1.79, the highest Cepheid 1.52. A trivial colour-amplitude classifier gets AUC = 1.0, which beats the GP's 0.936. Nothing shows the GP term measures "convection" rather than colour, brightness or calibration differences between the classes.
- The pure-chromatic model *hurts* Miras (−4.14) even though they have the largest colour variation. That is physically backwards and suggests the model is misspecified.

**P1 (SDP-DRO)**
- At ρ_cov = 50, the worst-case interval [−0.16, +11.79] μas **includes zero**.
- The H₀ number is an unregistered sensitivity toy.

**Lean**
- **Theorem 3a is a tautology.** The conclusion is the hypothesis with brackets moved (`simpa using h`), and despite its name it is not an "iff".
- **Theorem 3b** proves the result only at M = 10¹², not "every M ≤ 10¹²"; the monotonicity step isn't proved. The 3b and 3c inputs are assumed numbers, and 3c's H100 figure is assumed. Lean certifies the arithmetic, not those inputs.
- **Theorem 2a** places the RCCX phases only on the |11x⟩ block. That is not the actual Margolus phase pattern. It checks two phase choices, not the general case.
- The executed circuits use an exact 8-CZ CCZ, not RCCX, so theorem 2a certifies nothing that was run.
- Despite the filename `…AndLong`, **there is no Long-algorithm theorem**.
- I have not verified "EXIT 0" or the axiom counts; no build log was inspected.

## C. Final DDRA verdict

| Entry | Verdict |
|---|---|
| Grover/Dürr–Høyer Gaia DR4 orbit search | **COMMIT DEAD-END**, with the Toffoli-unit correction |
| QAE extreme-tail FAP | **COMMIT DEAD-END**, limited to the white-noise simulator |
| H2-1E prepaid-QROM benchmark | **PROVISIONAL (DEVELOPMENT_REVIEW)**, tagged *"G5-AMENDED / PROTOCOL DEVIATION"*. Do not label it "PASS Gate G5". |
| Tuna-9 diagnostic | **NEGATIVE / INCONCLUSIVE**, not PROVISIONAL-pass |
| P3 2D-sky GP Mira discriminant | **G6-P3 FAIL as pre-registered**. M3−M2 becomes an **exploratory hypothesis** needing a fresh lock on an independent, colour-matched sample. |
| P2 v5 | **G6-P2 FAIL**. Keep frozen v4. |

## D. Mandatory verbatim caveats

1. **G3:** "The pre-registration specified FTQC rates in Toffoli/s; results were computed in T/s (4–8 T per Toffoli). At the pre-registered 10⁶ Toffoli/s the FTQC/local-CPU ratio at M=10¹² is ≈1.8×, not 7.4×. The DEAD-END condition is still met. H100 throughput (3.3×10⁸ templates/s) is an assumed figure, not measured. At 10⁸ T/s the FTQC would be ≈13.6× faster than our local CPU at M=10¹²."
2. **G4:** "The p=10⁻⁹ AMS wall-clock is extrapolated linearly in log(1/p), not measured. AMS precision (≈33% relative error in p) was not matched to the QAE target (20%). Both results apply only to a Gaussian white-noise simulator and make no claim about real Gaia instrumental tails."
3. **G1:** "Quantization was audited on 68 templates per star with e ≤ 0.70 only. The 8 integer/sign bits are assumed, not measured, and observed Δχ² values (up to 380.8) exceed the ±128 range."
4. **G5/H2-1E:** "PROTOCOL DEVIATIONS: (i) 8 templates per instance were executed instead of the pre-registered 16; (ii) 42.75 eHQCs were consumed against a pre-registered cap of 40.0 eHQCs, which pre-run scripts treated as strict and which was relabelled 'soft' only after the spend. Results come from an emulator (quantinuum.sim.h2-1e), not a QPU, with 24 shots per instance. All scores were classically precomputed, and exact Long amplification used classically known K. No Gaia speedup of any kind is claimed."
5. **G5/Tuna-9:** "On the real Tuna-9 QPU, the only Gaia-derived single-iteration instance (BD-13 103, min-CZ) performed at chance (12.1% vs 12.5% uniform; −3.2σ vs the empirical null). The minimum-CZ compilation underperformed the SWAP-routed circuit. Significance values against the ideal 12.5% are inflated by measured readout bias. The '+95.6°/CCZ q[1] Z-drift' is an unarchived, in-sample, post-hoc fit and an untested hypothesis; a compilation/phase-convention error has not been excluded."
6. **P3:** "The pre-registered P3 gate (M3 vs Kepler M1, compact-control FP ≤ 10%) FAILED: 12/12 Cepheids exceeded ΔLPD > 5. The M3−M2 comparison was selected after unblinding and is exploratory. 29 of 30 pre-registered stars were analysed (one removed by an unregistered n<25 cut; 2,307 transits). Group membership is perfectly separable by colour span alone, so the GP term is not shown to trace convection."
7. **P2:** "G6-P2 FAILED its pre-registered ≥5 pp recall criterion (+2.2 pp midpoint, +1.7 pp high-e). The +8.7 pp period-recovery gain is a non-pre-registered secondary metric. The single new v5 trigger (e=0.95, near the 91.3 d alias) is presumed spurious."
8. **P1:** "SDP-DRO is purely classical. At ρ_cov=50 μas² the worst-case zero-point interval includes zero. The H₀ figure is an unregistered sensitivity illustration."
9. **Lean:** "Lean results certify arithmetic over assumed or empirical inputs only. Theorem 3a is a tautology. 3b holds at M=10¹² only. The RCCX theorem uses a simplified phase model and does not cover the executed 8-CZ CCZ circuits. No Long-algorithm theorem is formalised. Build status was not independently reproduced."
