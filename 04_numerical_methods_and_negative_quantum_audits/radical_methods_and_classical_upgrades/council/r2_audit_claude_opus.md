I've finished the spot-checks (Lean file, axiom audit, and the key parts of scripts `03`, `04` and `05b`). The audit report follows.

# Blind Round-2 Audit: Gaia DR4 Three Radical Methods

**What I read:** `lean/RadicalMethodsTheorems.lean` (all of it), `results/05c_lean4_axiom_audit.txt`, `04_…py` lines 36–145 and 320–425, `05b_…py` lines 398–637, and targeted searches of `03_…py` and `03b_…py`.
**What I did not open:** the JSON outputs, `05a`, the figures and the scout files. Any number below marked "not independently checked" comes from the dossier only.

---

## 1. Numbers and formulas: verified vs suspect

### Verified (recomputed by hand or confirmed in code)
| Item | Check |
|---|---|
| `V_95 = V_05 + 1.96·se_05` | −88.65 + 1.96 × 79.03 = **66.25** ✓, √V = 8.14 ✓ (`04:130`) |
| Z2 nominal | −6.10 / 2.29 = **−2.66σ** ✓ |
| Z2 at V_95 | var_extra = 66.24 × (1/8 + 1/6) = 19.32 → SE = √(5.244 + 19.32) = 4.956 → **−1.23σ** ✓ (`04:138-140`) |
| M* formula | `M* = (π/4 · R · t_Q)²` (Grover √M vs linear classical), with R = 330,729 and t_Q = 105.1 s → (2.730e7)² = **7.45e14** ✓ (`03:341`) |
| α measure | `‖y‖₁/‖y‖₂` and the √(2n/π) reference are as described (`03:123,158`; `03b:79`) |
| G1.2 kill rule | median isotropic \|F\|² error > 5% or more than 1% of frequencies with κ > 100. This is a sensible pre-registered rule (`03:167`) |
| Gate 11 FWER | The 99% quantile of the max standardized residual is calibrated on 10k nulls and checked on a fresh 10k. The method is correct (`04:344-361`) |
| 2-edge theory | Unique k-sparse recovery modulo gradients needs 2k < λ, because a nonzero gradient's support contains a cut of size ≥ λ. K₃,₃ (λ=3, k=2) breaking down and K₆ (λ=5) passing is consistent with this |
| 05b at p=0 | The CX·RZ·CX + RZ layer is diagonal in Z, so the p=0 sampling distribution is exactly \|ψ_FCI\|² (`05b:482-488`) ✓ |

### Suspect or needing correction
1. **Pooled QSO SE uses the wrong estimator (`04:125`).** The per-bin results report jackknife SEs (265.9 / 210.2 / 129.4), but the pooled `<0.5°` result that drives V_95 and Z2 uses `se_indep`. That SE assumes the formal `parallax_error` is correctly calibrated.
   - Combining the three jackknife bins by inverse variance gives roughly **V ≈ −67 ± 102 μas², so V_95 ≈ 133 μas²**. That is above the EDR3 reference of 100 μas², and Z2 at that floor is about −0.9σ.
   - So V_95 = 66 quietly suggests that an EDR3-scale floor is ruled out. Under the jackknife estimate it is not.
   - The main conclusion (the floor can't be ruled out) becomes stronger, but the numbers are wrong.
2. **The Z2 floor propagation contradicts the script's own comment (`04:115-119`).** The comment says a spatially constant floor cancels to first order in a within-field Mid−Faint bridge. Line 138 then adds the full uncancelled `V/8 + V/6`, with equal weights and the assumption that fields are independent.
   - That is a worst-case upper bound on the effect, not a measurement. The dossier word "proving" overstates it.
3. **The G3.5 mixed-case pass is within Monte Carlo noise.** The result is L2 73.0% vs L1 94.0% with n = 300 paired trials. The SE of the difference is about 2.9 pp, giving a 95% CI of roughly **[15, 27] pp** against a 20 pp threshold. The adjacent case (+28.3 pp) is robust.
4. **The G3.5 L2 baseline is a weak, one-pass test (`04:415-416`).** It takes the top-2 standardized residuals from a single fit, with no sequential deletion or iterative reweighting. That baseline is known to suffer from masking, so it inflates L1's advantage.
   - Also, the "studentized" scores use a known σ, so they are really standardized, not studentized, residuals.
5. **The G3.3 comparison is unpaired (`04:381`).** L2 uses 1000 trials and L1 only the first 300, and 300 is not a multiple of 9 edges.
   - The "L2 slightly beats L1" gap (64.9 vs 59.7) is about 1.7σ, which is not significant.
6. **The M* figure ignores the log factor and compares unequal tasks.**
   - R is fixed at the M = 65,536 rate. The measured rate already falls to 275k/s at 262k frequencies, and extrapolating log M out to about 7e14 lowers M* by roughly 5–10×.
   - NUFFT computes the whole periodogram. The √M quantum cost only covers finding the peak and leaves out amplitude-estimation precision costs.
   - Both effects favour the quantum side, so the dead-end still stands. But **7.45e14 is an order-of-magnitude figure**, and the "~10²⁰ vs GPU" number was never measured.
7. **Timing is single-shot.** The benchmarks (`03:299-319`) use one `perf_counter` run with no warm-up or repeats, so the "2.2× faster" figure is noisy.
8. **`05b` HCI uses the full dense H (`05b:419`).** The step `H[:, idx] @ c` costs O(D) over the whole FCI space. That is fine at D ≤ 784, but "<0.05 s" says nothing about how HCI scales. This is a wording issue, not a fairness issue.
9. **`05b` fairness tilts toward SQD, which is acceptable for a kill test.**
   - `initialize` is noise-free, and noise applies to only one layer.
   - Configuration recovery uses `occ_probs` taken from the exact FCI state (`05b:532-538, 628`), so oracle information leaks into SQD.
   - The noisy 16q headline numbers rest on **5 seeds** at 10k shots, and on 3 seeds at 1e5 shots for 12q noisy runs. The ledger should say this.
   - `E_corr` uses the minimum diagonal element as the reference, not a self-consistent HF energy. It should be labelled that way.
10. **Stale metadata in `04`.** The docstring says θ runs over [0.02°, 10°] with 58,372 QSOs. `theta_edges_deg` and `max_chord` (5°) are never used, and the actual run is 58,365 QSOs at < 2°.
11. **Not independently checked:** the G1.1 H(e) table, G1.4 error values, the 03b value 1.50e-14, all of 05a (0/19 WDs), B_c = 692.8 MG, the GIAO 1.78e-14, the "2/69 grid points", λ(ZP-v5) = 2, and the leverages.

---

## 2. Lean 4 audit

**Soundness:** The axiom audit shows only `propext` and `Quot.sound`, and three theorems use no axioms at all. There is no `sorry`, no `Classical.choice`, no Mathlib and no custom axioms. I could not re-run the compiler (read-only), but `#print axioms` output only appears if every theorem compiled, so the audit file is consistent with a clean build.

| Theorem | Non-vacuous? | Scope caveats |
|---|---|---|
| `cycle_gauge_invariance` | ✅ A real general lemma | Over ℤ only (no ℝ or weighted case) |
| `k4_exact_CB_zero`, `ring4_exact_CB_zero` | ✅ Finite certificates proved by `decide` | Fixed instances only |
| `k4_unique_single_edge_identifiable` | ✅ A real argument via 2×2 minors | Noiseless and integer-valued; covers K₄ only. The general **2k < λ theorem is not formalized** |
| `ring4_counterexample_not_identifiable` | ✅ A valid witness | — |
| `lcu_cauchy_schwarz_alpha_bound` | ✅ Real Cauchy–Schwarz | Over ℤ lists. The step to **α ≤ √n (division, sqrt, ℝ) is not formalized**, so the docstring's "proving α ≤ √n" overstates it |
| `phase_bit_decomposition_additive` | ✅ True but trivial | Integer weights, no mod-2π, no RZ/unitary meaning |
| `sqd_rayleigh_ritz_lower_bound` | ❌ **Tautological.** The hypothesis `hGlobalLB` *is* the conclusion, applied at `embed v` | No Hermitian matrix, Rayleigh quotient or subspace. It is not "the exact SQD variational lower bound" |
| `sqd_nested_subspace_monotone` | ⚠️ Nearly trivial | `E_S1` is only *reached*, never shown to be the minimum on S1. No linear structure |

The docstring also refers to `k4_exact_and_single_edge_identifiable`, which does not exist; the actual name is `k4_unique_single_edge_identifiable`.

---

## 3. Claim-boundary and DDRA hygiene audit

| Proposed entry | Assessment |
|---|---|
| **DEAD-END** `…quantum_phase_compiled_lcu_qsp_astrometry` | Well supported, since G1.2 and G1.5 each kill it on their own. The scope should be "this LCU/QSP design under the stated resource model", not periodogram quantum speedups in general. Label M* as order-of-magnitude and drop or flag the GPU 10²⁰ figure. |
| **VALIDATED CLASSICAL** `…exact_schur_nufft_1d_astrometric_periodogram` | The numbers look sound, but the **prior-art attribution is missing**. NUFFT/fast-χ² periodograms are established (Press & Rybicki 1989; Leroy 2012; Garrison et al. 2024 `nifty-ls`/FINUFFT). Validation covers one star at M = 2048 and timings are single runs. "Exact" in the name means accurate to about 1e-12, not exact arithmetic. |
| **DEAD-END** `…ac_sqd_magnetic_wd_advantage` | The AC half is decided by physics: M and log g do not enter H(B). The SQD half was tested on toy 2D models (D ≤ 784) where FCI is trivial, so the ledger must state that scope. The kill is conservative, because SQD got an FCI oracle plus FCI-informed recovery and still lost. |
| **VALIDATED CLASSICAL DIAGNOSTIC** `…astroqec_hodge_l1_calibration_audit` | The "QEC" branding on a strictly classical estimator is a hygiene risk; the disclaimer helps, but the name should be neutral. The QSO SE inconsistency, the Z2 worst-case framing, the marginal G3.5 pass and the weak L2 baseline all need fixing before commit. |
| **DEAD-END** `…apxp_110d_qtda_speedup` | Acceptable, but it rests on the literature (Berry et al., PRX Quantum 2024) with no empirical test here. Tag it "literature-based dead-end". |

There is no remaining quantum hype in the two classical entries apart from the "AstroQEC" name and "code distance" wording.

---

## 4. Findings by severity

**P0:** None.

**P1 (must fix before commit)**
- **P1-1** `04:125-130`: Recompute the pooled `<0.5°` V with jackknife or bootstrap SE, then redo V_95 and every Z2 recalculation. Stop implying that an EDR3-scale 100 μas² floor is excluded.
- **P1-2** `04:136-141`: Relabel the Z2 recalculation as a worst-case (uncancelled) upper bound, consistent with the script's own cancellation note at lines 115–119. Replace "proving" with "shows that it cannot be excluded".
- **P1-3** G3.5: Report binomial or paired CIs. Re-grade the mixed case as a "marginal pass (CI includes 20 pp)". Add an iterative L2 baseline (sequential deletion or IRLS-Huber) before claiming L1 beats L2 by ≥ 20 pp.
- **P1-4** Lean: Describe `sqd_rayleigh_ritz_lower_bound` and `sqd_nested_subspace_monotone` as abstract monotonicity lemmas whose hypotheses carry all the physics, not as "exact SQD/HCI variational bounds". State that the general 2k < λ result and the ℝ/√ step of α ≤ √n are not formalized.
- **P1-5** NUFFT entry: Add prior-art attribution (Press & Rybicki 1989; Leroy 2012; nifty-ls 2024) and narrow the novelty to exact-G(ω) for the 1D astrometric model.

**P2 (polish)**
- **P2-1** Treat M* as an order-of-magnitude figure, account for the log-M rate drop, and flag or remove the GPU 10²⁰ figure.
- **P2-2** Repeat timings with warm-up and report median and IQR.
- **P2-3** In `05b`, document the seed counts (5 or 3 for noisy runs), the oracle-informed recovery, the minimum-diagonal `E_corr` reference, the non-scalable dense-H HCI, and the D ≤ 784 toy scope in the DEAD-END text.
- **P2-4** Re-run G3.3 with L1 and L2 on the same trials.
- **P2-5** Fix the stale `04` docstring and unused variables, and the wrong theorem name in the Lean header.
- **P2-6** Give the Method 3 ledger entry a neutral name instead of the "QEC" branding, and tag the QTDA entry as literature-based.

---

## 5. Binding verdict

| Entry | Disposition |
|---|---|
| DEAD-END `gaia_dr4_quantum_phase_compiled_lcu_qsp_astrometry` | **APPROVE_FOR_DDRA_COMMIT** (P2-1 caveat) |
| VALIDATED CLASSICAL `gaia_dr4_exact_schur_nufft_1d_astrometric_periodogram` | **HOLD_PENDING_FIXES** (P1-5) |
| DEAD-END `gaia_dr4_ac_sqd_magnetic_wd_advantage` | **APPROVE_FOR_DDRA_COMMIT** (P2-3 scope text) |
| VALIDATED CLASSICAL DIAGNOSTIC `gaia_dr4_astroqec_hodge_l1_calibration_audit` | **HOLD_PENDING_FIXES** (P1-1, P1-2, P1-3) |
| DEAD-END `gaia_dr4_apxp_110d_qtda_speedup` | **APPROVE_FOR_DDRA_COMMIT** (P2-6 tag) |
| Lean 4 certificate bundle | **HOLD_PENDING_FIXES** (P1-4: descriptions only, the proofs themselves are sound) |

**Overall package: HOLD_PENDING_FIXES.** There are no P0 blockers, and all three quantum dead-ends are sound and can be committed now. The two classical entries and the Lean descriptions need the P1 fixes, which are corrections to statistics and wording, not redesigns.
