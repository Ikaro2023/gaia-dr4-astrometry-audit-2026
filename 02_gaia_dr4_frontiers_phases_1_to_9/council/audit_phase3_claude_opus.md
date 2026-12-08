# Phase-3 Adversarial Cross-Audit: Verdicts

**Verification scope.** My on-disk recomputation calls (parquets, lock JSON, script diffs) returned no output I can report. So this audit rests on the dossier text, hand re-derivation of its arithmetic, and the git-status snapshot. I treat as unverified anything that depends on the lock JSON's contents.

---

## 0. Cross-cutting governance flaws

| ID | Sev | Flaw |
|---|---|---|
| G-1 | **P0** | **The lock binds the wrong code.** Only `p3_epoch_engine.py`, `dr4_lib.py` and the lock JSON are hashed. Scripts `21`–`24` and `22b` are not hashed at `f9fe21c`. Those scripts hold every decision-relevant choice: `thr_unified`, split definitions, the ZP-chain sign algebra, the `s>100 AU` reinterpretation, and the P4 cleaning asymmetry. Any of them could have changed after unblinding without breaking the lock. Required: `git diff f9fe21c 66b17f3 -- scripts/2[1-4]*.py scripts/22b*` must be shown in the dossier. Any change to a threshold, cut or split is a protocol deviation. |
| G-2 | **P1** | **Outputs are not bound to the commit.** `data/`, `figures/`, `scripts/26_run_phase3_blind_council.py` and the dossier are all untracked (`??`). The claim "every parquet saved" is true on disk only. Nothing cryptographically ties `p3_*.parquet` to `66b17f3`. Required: a committed `MANIFEST_P3.sha256` covering every parquet and JSON. |
| G-3 | **P1** | **Possible post-hoc threshold.** `thr_unified = 10.00` is described as derived from `q99` values computed on the same run. Unless `10.0` appears literally in the lock JSON, P2-B FPR and power are evaluated at a data-chosen operating point. |
| G-4 | **P1** | **HARKing in `22b`.** The `s≈100 AU` two-population "discovery" was found on the 710-pair holdout that it is now proposed to rescope. It is exploratory and cannot support any registry promotion. |

---

## 1. Gate P2-A / P2-B: AEN-free calibration and eccentric search

### Flaws

| ID | Sev | Flaw |
|---|---|---|
| A-1 | **P0** | **The scan-direction split fails the pre-registered window in both clean regimes.** `std(z)` is 1.329 (clean) and 1.293 (bright), both outside `[0.85, 1.25]`. The clean time-block (1.238) passes by 0.012. Bright time-block `mad = 1.278` is also outside. Two readings: (a) the lock named odd/even as the only criterion, in which case the gate tested the split least sensitive to correlated noise; or (b) all splits were gated, in which case **P2-A FAILED**. Either way, "PASSED" is not defensible unqualified. |
| A-2 | **P1** | **Even odd/even shows core inflation.** Inverting `frac1s` (Gaussian = 0.683) gives effective σ: odd/even 0.63–0.64 → 1.09–1.12×; time-block 0.56–0.62 → 1.16–1.30×; scan-dir 0.58–0.61 → 1.17–1.24×. The catalogue σ is underestimated by about 1.1–1.3× in every split, not only the "systematic" ones. |
| B-1 | **P0** | **The null suite is weaker than the measured floor.** `corr_ou_blend_wobble` (0.35σ OU + 0.35σ harmonic) gives total σ ≈ √1.245 = 1.116×. The measured floor is 1.24–1.33×. Δχ² of correlated residuals scales roughly with (1.33/1.116)² ≈ 1.42. At realistic amplitude, the wobble family's `q99` (10.45 now) and its FPR at `thr=10` would rise. The FPR gate was passed against a null that understates the data's own systematics. |
| B-2 | **P1** | **Pooling hides the failing family.** Pooled FPR 2/600 = 0.33% is diluted by 450 model-matched nulls, of which 7p_accel and 5p_gauss are nearly guaranteed to be zero. The only realistic family has 2/150 = 1.33%, Wilson 95% `[0.37, 4.7]%`; its upper bound exceeds 2.5%. Also, `thr = 10.00 < q99(wobble) = 10.45`. |
| B-3 | **P1** | **No real-star empirical FPR.** The engine was never run as a detector on the 179 clean and bright real stars, with ΔBIC>10 counts vetted against NSS. Exactly one real star was tested (van Maanen 2, ΔBIC = +1.26). This is the decisive missing measurement. |
| B-4 | **P1** | **Detection only, not characterisation.** Period and eccentricity recovery among detections were not reported, although `P_best` exists per trial. "Orbital vetting" requires P recovery, e.g. within 5% or a flagged 2× alias, for at least 90% of detections. |
| B-5 | P2 | "SNR" is undefined in the dossier: per-epoch or integrated, and is σ catalogue or inflated? The scan-law regime mix of the 40 laws is unstated (clean only, or mixed?). Power at 1,750 d, close to the ~2,000 d baseline, conflates with acceleration; report it separately. |
| B-6 | P2 | The van Maanen 2 power grid is a single scan law and two eccentricities. It is a useful anecdote, not a gate. |

### Claim verdicts

| Claim | Verdict |
|---|---|
| AEN-free calibration passes for clean/bright | **DOWNGRADE.** Odd/even passes; non-interleaved splits fail or are marginal (A-1). |
| Elevated RUWE shows a ~3.1× unmodeled residual | **SUPPORT.** RUWE>1.2 is excluded from scope. |
| FPR 0.33% at ΔBIC>10 | **SUPPORT WITH CAVEAT.** It is a pooled point estimate. The worst-family upper CI is 4.7%, and the null is under-amplitude (B-1, B-2). |
| Power 99.4% at SNR≥2.5 (156/157, Wilson lower ≈ 96.5%) | **SUPPORT WITH CAVEAT.** This is power under catalogue-σ noise. Power at 1.33× inflation and P recovery are untested. |
| van Maanen 2 is null; 92% power at 0.10 mas, e=0.685 | **SUPPORT** for that star only. |

---

## 2. Gate P2-C: external-truth PAIR_M1 holdout

### Flaws

| ID | Sev | Flaw |
|---|---|---|
| C-1 | — | **The gate failure is real and correctly reported.** Recall 4/40 = 10% (CI 4–23%) against a ≥45% target. |
| C-2 | P2 | **The OR definition is unstated.** Treating all 670 non-literature pairs as negatives (114 Dyn_OR among them) gives OR = (4·556)/(36·114) ≈ 0.54, 95% CI ≈ [0.19, 1.55], not 0.41. State the negative class. Both values fail ≥4.0. |
| C-3 | **P0** | **The "physics discovery" is largely definitional.** Γ_K is the ratio of observed acceleration to the maximum Keplerian acceleration. The maximum falls as s⁻² and as distance grows. At s ≈ 300 AU and d ≈ 388 pc, the denominator is ~2×10⁻³ mas/yr², so any significant PAIR_M1 acceleration from any source gives Γ_K ≫ 1. Several reported results are therefore near-tautologies: the Mann-Whitney test on Γ_K (p = 4e-54) restates the trigger, and the s/plx split is the denominator's scaling. At s>100 AU, Dyn_OR ≈ "accel_snr ≳ few." It is not an independent dynamical test. |
| C-4 | **P0** | **The rescope has no external validation.** The literature triples have median s ≈ 18 AU. The number of externally confirmed systems among the 118 s>100 AU triggers is not reported and is likely ≈ 0. The text also leaves the cause of the "impossible" acceleration open. There are three alternatives, and only one is an artefact: (i) a real inner binary whose photocentre wobble (P ~ 1–10 yr) aliases into acceleration, which *is* a triple; (ii) a PAIR_M1 solution pathology from sub-arcsec resolution, colour or attitude; (iii) chance or unbound projection. "Dynamical-impossibility veto" assumes (ii) without evidence. |
| C-5 | P1 | **RVS adjudication is uninformative.** 53% of pairs carry RVS_SB flags because of slit blending, and the clean negative set has N = 14. The "FPR = 21.4%" and the Phase-2 H2 re-adjudication carry ~no evidential weight; label them as such. |
| C-6 | P2 | Mechanism language such as "inner orbits average out over 5.5 yr" is untested. Short inner periods average out; periods of 1–5 yr do not. The truth set's inner-period distribution was not examined. |

### Claim verdicts

| Claim | Verdict |
|---|---|
| Gate P2-C failed | **SUPPORT** |
| Two distinct populations split at s≈100 AU | **SUPPORT WITH CAVEAT.** This is descriptive and partly definitional (C-3). |
| Dyn_OR is an exact 2-body dynamical-impossibility filter for corrupted distant solutions | **REJECT** as stated. It is untested against truth, and the "corrupted" versus "triple" attribution is unresolved (C-4). |

---

## 3. Gate P1-A / P1-B: ZP chain and alias holdout

### Flaws

| ID | Sev | Flaw |
|---|---|---|
| Z-1 | **P0** | **The sign algebra of the chain needs a demonstration.** Hand-summing the stated terms gives +4.33 − 0.68 − 2.15 = **+1.50**, but the dossier reports **−1.50**. That holds only if `zp_off ≡ −Σ`. Second, if each Δϖ is defined as (fainter − brighter), then zp_bright = zp_faint − Δ. Propagated that way, zp_Ceph = 4.33 + 0.68 + 2.15 = **+7.16 μas**. Against SH0ES free-ZP −12.1 ± 4.5, that is about 2.6σ (with ±5.99), not 1.4σ, and the fixed-ZP H₀ moves. Required: a one-line derivation with explicit Δ convention, explicit L21-applied or not, and explicit sign convention matching Riess's fitted zp. This decides the headline H₀. |
| Z-2 | **P0** | **Magnitude mismatch at the QSO→bridge junction.** The pooled QSO value +4.33 is dominated by G ∈ [18.8, 21] (N = 9,820, +6.53). The bridge secondaries are mostly G₂ < 18.8 (N = 1,386 of 1,928). The magnitude-matched anchor is the bright-QSO value **−0.32 ± 3.47**, which shifts the chain by about −4.6 μas and grows σ_meas from 3.31 to about 4.3. The pooled-QSO choice is not neutral. |
| Z-3 | P1 | **Colour transfer is unmodelled.** QSOs have BP−RP ≈ 0.6–1.0; most bridge secondaries have BP−RP ≥ 2.2 (N = 1,557). The 2.6σ colour split (−9.86 vs +3.25) is a 13 μas swing. A ±5 μas colour term (total ±7.8) should be mandatory, not optional. |
| Z-4 | P1 | **The spatial floor is assumed, not measured.** The dossier uses 5.0 μas, but the measured 10-pixel QSO scatter is 8.87 μas. Per pixel, the statistical error is about 2.11·√10 ≈ 6.7, so the intrinsic spread is about √(8.87² − 6.7²) ≈ 5.8. Use ≥5.8, and note that the QSO pixels are not the Cepheid sky (Galactic plane). |
| Z-5 | P1 | **Ladder contiguity is not shown.** The A3 secondary G range must overlap the A2 primary range [13.5, 16.5], and the window-class and gating boundaries at G ≈ 11/12/13 must be crossed explicitly. A3 primaries reach 11.3, straddling the G = 11 boundary. |
| Z-6 | P2 | **Count inconsistencies.** Bridge sub-splits sum to 1,943 and 1,933, against a stated N = 1,928. The upper colour bin edge is 3.8, against a maximum of 3.895. |
| Z-7 | P1 | **QSO purity is not externally checked.** There is no Milliquas or SDSS confirmation; PM purity alone does not exclude stellar contaminants at G > 20. |
| L-1 | — | **The alias null is well powered.** Hand-computed: Low-SNR Orbital OR ≈ 0.88, 95% CI [0.77, 1.00]; OrbitalAlternative OR ≈ 1.03, CI [0.77, 1.39]. Both CIs exclude the pre-registered OR ≥ 1.5. The geometric window checks: 4·ln(1.05/0.95)/ln(250/35) = 0.2037. |
| L-2 | **P1** | **The surviving "dark-tail" scope can never be holdout-validated in DR4.** There are N = 3 in 48 shards because Phase-1 consumed the all-sky dark ORBITAL_M1 population. The claim "enrichment is confined to the dark high-m₂ tail" is development-sample only. |

### Claim verdicts

| Claim | Verdict |
|---|---|
| zp_QSO = +4.33 ± 2.11 (zero-PM, 12 pixels) | **SUPPORT WITH CAVEAT** (Z-7, magnitude dependence) |
| Faint bridge Δϖ = −0.68 ± 2.35 | **SUPPORT WITH CAVEAT** (colour split, Z-3) |
| Red bright WB colour bins; the Phase-2 +8.52 fluke vanishes | **SUPPORT** |
| zp_off = −1.50 ± 5.99, "zero-Cepheid, truly external" | **DOWNGRADE.** Sign convention unproven (Z-1); magnitude-matched anchor ignored (Z-2); colour and spatial terms underestimated (Z-3, Z-4). |
| H₀ = 73.76 ± 0.98 / ±1.33 | **DOWNGRADE** pending Z-1 and Z-2. Recompute for zp ∈ {−1.5, −6.1, +7.16} with σ ≈ 9–10 μas. |
| Zero alias excess on general Orbital/OrbitalAlternative | **SUPPORT** |

---

## 4. Closures P3 (Miras) and P4 (wide binaries)

| ID | Sev | Flaw |
|---|---|---|
| M-1 | **P1** | **Metric mismatch.** The Miras are measured as raw post-M1 AL RMS, which includes measurement noise. The controls are a quadrature-subtracted excess, inferred from χ²/dof rather than transits. The 12.7× ratio is therefore inflated. Comparing like with like (total control RMS, ~0.1 mas at G ≈ 7) likely still gives ≳5×. |
| M-2 | **P1** | **Control selection is circular.** The controls come from the Golden Sample, which was selected for clean astrometry (low RUWE and χ²). The Miras were not. The control excess is biased toward zero by construction. |
| M-3 | **P1** | **Variability confound.** Miras swing 1–3 mag in G per transit, crossing gating, window-class and saturation regimes at G ≲ 6–8. Matching ⟨G⟩ does not control per-transit G. The excess may be calibration-regime switching rather than photocentre or convection. Required: residuals versus per-transit G, or versus gate. |
| M-4 | P2 | Chromaticity is uncontrolled: Mira BP−RP is 4–7, against ≥1.2 for the red controls (C_sky p = 0.091, open). |
| W-1 | **P1** | **Asymmetric cleaning.** Contaminants were removed from the 183 wide pairs only, while the control pool still contains about 7.65% close perturbers. That biases any wide/control ratio and the likelihood comparison. |
| W-2 | **P0** | **The P4 result is prior-driven.** Both models pull m_s to 0.85–0.88, against a N(1, 0.05) prior (2.4–3σ prior tension). With m_s free, ΔlnL rises from +0.39 to +2.32 in QUMOND's favour. Mass scale is degenerate with the MOND boost, since v² ∝ G_eff·M. The mocks were generated and fit only with the fixed prior. The conclusion must be reported under free m_s, with mocks that also fit m_s freely. |
| W-3 | P1 | **The framing overstates consistency.** P(≥+0.39 \| Newton) = 0.060 ± 0.019 (MC) and P(≤+0.39 \| QUMOND) = 0.179. Calling the data "consistent with both" hides that it sits in Newton's 94th percentile. The honest wording is: inconclusive, with a mild preference for QUMOND that is sensitive to the prior. The +22 lnL gain from embedding triples was model selection on the same data. |
| W-4 | P2 | Faint comovers 3/183 vs 1/183 (p = 0.31) can only exclude large differences; report the detectable effect size. |

| Claim | Verdict |
|---|---|
| Miras show ≫ excess AL scatter at matched ⟨G⟩ | **SUPPORT WITH CAVEAT.** Direction robust; magnitude (12.7×) and mechanism not (M-1 to M-3). |
| Full-catalogue G<21 isolation; wide ratio 1.176 ± 0.072 | **SUPPORT WITH CAVEAT** (W-1) |
| Embedded triples plus mocks: both models consistent | **DOWNGRADE** to "inconclusive, prior-sensitive" (W-2, W-3) |

---

## 5. DDRA qualification and registry verdicts

### Q1: `gaia_dr4_kepler_closure_and_epoch_veto_v1`

| Component | Verdict |
|---|---|
| Combined method | **REMAINS `PROVISIONAL`.** Correct. |
| Rescoping Dyn_OR to an "s>100 AU 2-body impossibility veto" | **NOT APPROVED.** It is post-hoc (G-4), largely definitional (C-3), and has zero external truth (C-4). Record it as an exploratory hypothesis `H-P3-S100` inside the PROVISIONAL entry, not as a qualified scope. |
| (a) Promote `gaia_dr4_aenfree_eccentric_epoch_search_v1` to `QUALIFIED` | **REJECT promotion.** Register it as a standalone method with status **`PROVISIONAL`**. |

**Missing gate for the epoch engine: "Gate P2-D, systematics-matched qualification."** It must be pre-registered and must hash `21`.

1. **Error model.** Lock a σ-inflation factor of 1.33 (worst measured split), or a fitted OU and harmonic model. That model must reproduce the measured time-block and scan-direction `std(z)` and `frac1s` on the 40 scan laws to within ±0.05.
2. **Nulls.** At least 300 trials of the matched-systematics family. Pass: per-family FPR upper Wilson bound ≤ 5% and point estimate ≤ 2.5%, at a `thr` fixed in the lock.
3. **Real-star FPR.** Fresh clean and bright single stars (G < 16, RUWE < 1.2, no NSS solution, N ≥ 200, disjoint from the 239). Pass: ΔBIC > thr in ≤ 2.5% after NSS cross-vetting.
4. **Power and characterisation.** At inflated noise: power ≥ 80% at SNR ≥ 2.5, and P recovered within 5% (or flagged 2×/½× alias) for ≥ 90% of detections.
5. **Provenance.** A manifest of hashed outputs (G-2).

Passing 1–5 would justify `QUALIFIED` for the scope "clean/bright single-star, RUWE < 1.2, ΔBIC_ecc > thr_locked, σ-inflated."

### Q2: `gaia_dr4_parallax_bias_and_alias_veto_v1`

**REMAINS `PROVISIONAL`.** Confirmed. The alias-veto component should be **narrowed in text** to the dark high-m₂ ORBITAL_M1 tail and marked *non-holdout-validatable in DR4* (L-2). Its only qualification path is an injection-recovery study with real scan laws, or external RV truth.

Conditions for a standalone **`gaia_dr4_bright_red_zp_chain_v1`**:

1. **Sign-convention derivation.** Resolve Z-1 explicitly and recompute H₀.
2. **Magnitude-matched anchor.** Use a G-dependent QSO zp fit evaluated at the bridge-secondary G distribution, not the pooled QSO value (Z-2).
3. **Colour term.** A fitted colour slope across the bridge, propagated with its uncertainty (Z-3).
4. **Spatial term.** At least the measured ~5.8 μas, plus a plane-versus-high-latitude test (Z-4).
5. **External truth.** At least one check against an independent bright-star parallax truth: VLBI radio stars, detached EBs, or bright cluster members. Pass: |Δ| < 2σ with σ_total ≈ 9–10 μas.
6. **Lock.** Scripts `23` and the chain formula hashed before re-execution.

### Q3: proposed DEAD-END records

| Record | Verdict | Required edits |
|---|---|---|
| **DEAD-43** | **SUPPORT WITH CAVEAT** | Keep the falsification facts: 710 pairs, 12/12 pixels, recall 4/40 = 10% [4, 23]%, AUROC(Γ_K) = 0.463, OR with its negative-class definition and CI. **Remove** the mechanism sentence ("inner orbits average out… Dyn_OR isolates…"); it is untested (C-4, C-6). Add: "RVS-flag adjudication non-informative due to slit blending." |
| **DEAD-44** | **SUPPORT WITH CAVEAT** | Add ORs with CIs: Low-SNR 0.88 [0.77, 1.00]; OrbitalAlternative 1.03 [0.77, 1.39]; both exclude the pre-registered 1.5. Scope to P ∈ [35, 250] d and state the SNR-class definitions. Replace "alias enrichment is confined to the dark high-m₂ tail" with "residual dark-tail enrichment is development-sample only (holdout N = 3); not validated." |

---

## 6. Priority order before any Phase-4 claim

1. **G-1.** Diff scripts `21`–`24` and `22b` against `f9fe21c`; disclose every deviation.
2. **Z-1.** Derive the ZP sign convention. This alone may move the headline H₀.
3. **W-2.** Rerun P4 with m_s free in both the data fit and the mocks.
4. **A-1, B-1, B-3.** Pre-register and run Gate P2-D.
5. **G-2.** Commit a hash manifest for `data/` and `results/`.
