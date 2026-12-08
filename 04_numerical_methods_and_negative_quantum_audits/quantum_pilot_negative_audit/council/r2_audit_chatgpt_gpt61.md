**Verdict: accept the two model-bounded `DEAD-END` entries; retain hardware diagnostics and the P3 discriminant as `PROVISIONAL / DEVELOPMENT_REVIEW`. Reject the dossier’s unqualified “G5 PASS” and “P3 PASSES G6” claims.**

I did **not** read `council/r2_*`. All work was read-only; the sandbox prevented saving the requested project diary.

The lock’s SHA-256 matches exactly:

`2e51f10b3a4fe6f1082aa1686b528ed45f304d125387b30d00a7b3095d0d0c4e`

All **10 input-file hashes** also match. Independently reconstructed cohorts contain **1,586 development stars, 628 held-out stars, and zero overlap**.

| Gate | Referee verdict |
|---|---|
| G1 | **Empirical quantization test reproduced**, with implementation limits below. |
| G2 | **Restricted component-benchmark disclosure acceptable**; no end-to-end speedup established. |
| G3 | **DEAD-END under the stated resource model**, requiring rate-unit correction. |
| G4 | **DEAD-END under the simulator/resource assumptions**, with precision and timing caveats. |
| G5 | **Modified experiment succeeds descriptively; original registered protocol not satisfied.** |
| G6 P2 | **Detection-gain gate fails:** +2.2 pp and +1.7 pp are below +5 pp. |
| G6 P3 | **Registered control-specificity gate fails:** 12/12 Cepheids exceed M3−M1 >5. M3−M2 is exploratory. |

**Raw-shot verification**

H2-1E decoding independently reproduces all eight stored histograms. Hits in instance order I1–I8 are:

`23, 19, 23, 22, 21, 17, 16, 24`, each out of 24.

Therefore:

- **165/192 = 85.9375%**
- Uniform expected total: **60/192 = 31.25%**
- Gain: **54.6875 pp**
- Reproduced pooled Wilson gain interval: **[49.0629, 58.9022] pp**
- **8/8 positive point-estimate gains**

That interval treats pooled observations as binomial. Instances have different success probabilities, and two or three stars share each packed shot. It is not an exact dependence-aware interval. Preserving within-shot dependence gives an approximate gain SE of **2.28 pp**; the positive result remains clear.

For Tuna-9, I independently extracted  
`address = q[1] + 2q[4] + 4q[6]`  
from every supplied nine-bit histogram entry:

| Job | Recomputed marginal counts, addresses 0–7 | Marked hits |
|---|---|---:|
| 1810309 | `[1133,1077,1085,1044,996,994,942,921]` | 1133/8192 |
| 1810312 | `[994,1455,723,1326,595,1031,638,1430]` | 994/8192 |
| 1810320 | `[1478,1080,638,1072,1327,908,550,1139]` | 1478/8192 |
| 1810329 | `[2414,869,824,834,660,789,704,1098]` | 2414/8192 |
| 1810346 | `[2926,3081,441,414,232,238,431,429]` | 6007/8192 |

All match the JSON exactly: **40,960 counts retained, with no count removal during marginalization**. For job 1810312, `P(q[1]=1) = 0.639892578125`.

The uniform-control marked-state frequency is itself biased: **13.8306% versus 12.5%**, exact one-sided binomial `p ≈ 0.000174`. Consequently, the advertised enormous “σ” values are nominal tests against ideal uniform sampling, not calibrated evidence of advantage.

**Lean verification**

I directly ran:

```powershell
& 'C:\Users\OFFICE3\.elan\bin\lean.exe' lean/GaiaQuantumCrossoverAndLong.lean
```

Lean **4.16.0 returned exit 0**. Source inspection and printed dependencies establish:

- **8 theorems; zero `sorry`, `admit`, custom axioms, or `Classical.choice`.**
- Four theorems are axiom-free.
- Two depend on `[propext, Quot.sound]`.
- Two depend on `[propext]`.

However, [the purported crossover “iff” theorem](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/lean/GaiaQuantumCrossoverAndLong.lean:199) merely reassociates an assumed integer inequality. It does **not** prove the advertised square-root equivalence. The concrete CPU/H100 inequalities certify arithmetic constants, not oracle implementation, measured throughput, or physical runtime.

The RCCX theorem proves the encoded **CCX–Z–CCX conjugation**, not unrestricted equality to the usual three-qubit CCZ. No general phase-matched Long theorem appears in this file.

Using an independent NumPy statevector engine, I additionally verified all eight seven-qubit QROM circuits, complete score loading on every address, clean uncomputation, and all five Tuna circuit ideal success probabilities and CZ counts.

**Material corrections and deviations**

1. **8 versus 16 templates is a substantive protocol change.** The lock explicitly requires 16 templates per instance. Band merging, three-bit requantization, threshold modification, and K-dependent Grover/Long selection change the benchmark. Keeping eight stars does not preserve the original G5 experiment.

2. **42.75 eHQCs violates the registered cap.** The [lock](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_quantum_pilot_20261208/pre_registration/PILOT_PREREGISTRATION_LOCK.json:12) says `40.0`, and G5 explicitly says “cap <= 40 eHQCs.” It does not say “soft.” The overrun is **2.75 eHQCs, or 6.875%**. Zero USD expenditure satisfies a separate constraint. The supplied billing numbers reconcile; the asserted native-ZZ cause is not independently established by those numbers.

3. **G3 changes Toffoli/s to T/s.** The JSON crossover arithmetic reproduces, but the lock specifies **Toffoli rates**, whereas the results use **T rates**. Under the particularly optimistic compute-only interpretation of `10⁶ Toffoli/s`, the CPU ratio at `M=10¹²` becomes **1.84**, rather than 7.37. The required 10× advantage still fails.

4. **“Compiled reversible oracle” overstates the evidence.** The resource function is an operation-count model, not an emitted and verified arithmetic circuit. The quantization simulation retains floating-point Kepler/trigonometry and linear solving between rounding steps; it does not certify bounded fixed-point overflow, every arithmetic intermediate, or reversible implementation accuracy. I reproduced the four-star sweep and **20 fractional-bit minimum**, but not those stronger claims.

5. **AMS thresholds reproduce; equal-precision comparison remains unproved.** I reran all five seeded `10⁻⁷` replicates and the direct-MC validation. The **0.29948 s at `10⁻⁹` is extrapolated by 9/7**, despite its “measured” field name. Gaussian-invariant pCN does not establish adequate conditional mixing or 20% relative probability error. Nested eccentric QAE also addresses a different statistic from the measured circular AMS calculation.

6. **P3 registered specificity fails decisively.** From stored per-star values:
   - M3−M1 >5: **16/17 Miras, 12/12 Cepheids**.
   - Exploratory M3−M2 >5: **15/17 Miras, 1/12 Cepheids**.
   - M3−M2 AUC **0.9362745** reproduces.
   - Its quoted `p=4.45×10⁻⁵` is **one-sided**; two-sided Mann–Whitney is **8.8974×10⁻⁵**.
   - The chromaticity comparison likewise has two-sided **p=0.002087**, twice the quoted value.

   Raw processing yields 2,328 matched transits across 30 stars, but the `<25`-transit filter excludes one 21-transit star: **actual CV analysis is 29 stars and 2,307 transits**. Two in-memory reruns produced some per-star LPD differences, up to **12.3647**, while preserving both threshold counts and AUC. Exact numerical reproducibility therefore remains unresolved.

7. **Tuna Z-drift is an unverified post-hoc hypothesis.** The result JSON contains no fitted model or uncertainty supporting `+95.6°/CCZ`. The quoted job-04 prediction misses observation by approximately **3.63 observed-binomial SEs**. The claimed SSE, 0.00554, is about **26.7×** the approximate shot-noise SSE scale. This is not a validated physical diagnosis.

8. **Additional scope issues:** the BFS establishes an eight-CZ optimum within its searched parity-network construction, not all possible circuit families. Integer `round(7S/Smax) >= 6` corresponds approximately to `S/Smax >= 5.5/7`, not a literal continuous `6/7` cutoff. P1’s ±5.97 reproduces analytically for the implemented quadratic objective, but encodes an L2 systematic bound; it is not the worst case for independently bounded `|δᵢ|≤6.1` systematics. Under that box interpretation, the same weights give approximately **7.96 μas** RMS.

P2’s published summary is partly hard-coded from an earlier log. Its arithmetic is consistent, but I did not independently rerun all injections or recover their paired outcome arrays. The +8.7 pp period-recovery result cannot replace the registered detection-recall endpoint.

Include these caveats **verbatim** in the final report:

> “The Grover and QAE DEAD-END classifications apply to the stated workload, resource estimates, classical baselines, and runtime assumptions. They are not universal impossibility results.”

> “The preregistration specifies Toffoli/s, whereas the reported crossover table uses T/s. The reported 7.37-fold CPU slowdown requires the T/s convention; the registered 10-fold advantage criterion still fails under the optimistic compute-only Toffoli/s interpretation.”

> “The executed H2-1E experiment used eight templates per instance instead of the sixteen specified in the lock and consumed 42.75 eHQCs against a registered cap of 40.0. These are protocol deviations; the original G5 protocol was not satisfied.”

> “H2-1E is an emulator, not a physical QPU. Scores were classically precomputed. H2-1E and Tuna-9 results establish restricted circuit-component behavior, not end-to-end Gaia computation or quantum speedup.”

> “The P3 preregistered comparison against Kepler fails the compact-control specificity criterion: 12 of 12 Cepheids exceed ΔLPD(M3−M1)>5. The M3−M2 discriminant is exploratory and requires a newly locked independent validation.”

> “P3 cross-validation analyzed 29 stars and 2,307 transits after excluding one 21-transit star. The quoted small Mann–Whitney p-values are one-sided, and exact per-star LPD reproducibility remains unresolved.”

> “The +95.6°/CCZ Tuna-9 Z-drift interpretation is a post-hoc, unverified model hypothesis. Neither the fitted angle nor coherent self-rephasing has been established as the physical cause.”

> “The 10⁻⁹ AMS runtime is extrapolated, not measured. Simulator-tail calibration does not establish real-Gaia instrumental false-alarm probabilities, and equal relative-error precision between AMS and QAE has not been demonstrated.”

> “Lean 4.16.0 checks eight theorems with zero sorry and zero custom axioms; four are axiom-free and four use standard logical axioms. These proofs do not certify the full oracle, the Long hardware implementation, or physical runtime.”

Thus, **commit the two qualified `DEAD-END` entries and only provisional development-review entries for hardware diagnostics and P3**. Do not retain the current blanket gate-pass language.