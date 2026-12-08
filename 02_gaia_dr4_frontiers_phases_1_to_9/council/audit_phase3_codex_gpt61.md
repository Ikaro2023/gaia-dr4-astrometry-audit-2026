**Neither combined method qualifies. The proposed standalone epoch method should also remain `PROVISIONAL`. Both proposed dead ends are warranted with narrower wording—but `DEAD-43` and `DEAD-44` are already occupied.**

Audit basis: inspected implementation, pre-registration, Git history, saved parquet/JSON outputs and the live DDRA ledger; independently recomputed selected statistics and overlaps. No complete acquisition or simulation rerun. **P0** blocks the stated inference or promotion; **P1** materially limits interpretation.

| Qualification question | Verdict |
|---|---|
| Q1: `gaia_dr4_kepler_closure_and_epoch_veto_v1` | **REMAIN `PROVISIONAL`.** P2-A/B pass their written numerical criteria; P2-C fails. |
| Standalone `gaia_dr4_aenfree_eccentric_epoch_search_v1` | **Register only as `PROVISIONAL`.** Simulation validation does not yet qualify clean/bright real-star orbital vetting. |
| Q2: `gaia_dr4_parallax_bias_and_alias_veto_v1` | **REMAIN `PROVISIONAL`.** ZP transport/covariance remain unresolved; general alias enrichment fails. |
| Proposed triple-classifier dead end | **SUPPORT WITH CAVEAT**, using an available global ID and the corrected evidence scope below. |
| Proposed bulk-alias-filter dead end | **SUPPORT WITH CAVEAT**, using an available global ID; remove the claimed exclusivity to dark companions. |

**Pre-registration and provenance.**

- **SUPPORT:** all three supplied SHA-256 values match current files **and their bytes at commit `f9fe21c…`**. The principal AEN, executable, threshold and retained-row defects from Phase-2 were repaired.
- **P1:** execution scripts `21–24` were absent from the registration commit. The engine and acceptance document were frozen; the complete sampling, adjudication and analysis implementation was not.
- **REJECT universal persistence claim:** P2-A/B/C retain their rows, but `24` writes aggregate JSON without saving the matched-control assignments, isolation-neighbor results/flags, cleaned sample or individual mock statistics. Its control RMS is reconstructed through an approximation. `data/` is Git-untracked; no complete frozen input/output manifest accompanies the lock.
- A local Git timestamp establishes repository history, not independently attested absence of earlier executions. No evidence inspected establishes misconduct.

**Gate P2-A/B — numerical passage, restricted scientific qualification.**

| Claim | Verdict | Finding |
|---|---|---|
| AEN-free calibration meets registered acceptance | **SUPPORT** | Counts and clean odd/even dispersion pass. |
| Calibration represents sky-distributed clean/bright regimes | **DOWNGRADE** | All **120 clean stars occupy base pixel 0**; bright stars occupy four pixels. |
| Unified-threshold simulated FPR and power | **SUPPORT WITH CAVEAT** | Recomputed **2/600** null triggers and **156/157** high-SNR detections. |
| Production eccentric-orbit recovery is established | **DOWNGRADE** | Only **131/156 = 84.0%** detected high-SNR injections recover period within 10%. |
| van Maanen observed search is below threshold | **SUPPORT** | Saved observed result is `ΔBIC=1.256`. |
| van Maanen empirical exclusion power is 92–100% | **DOWNGRADE** | Actual sampling/errors, but synthetic Gaussian observations. |

Remaining flaws:

- **P0 for standalone promotion:** all **40 ordinary simulation scan laws** come from the single-pixel clean sample, spanning approximately **G=10.03–15.97**. There is **no bright-star injection/null validation** supporting the requested bright scope.
- **P0 for empirical target power:** both random and van Maanen signal trials use `Kepler_signal + Gaussian_noise`; they do not inject into observed residuals. The correlated-null family is synthetic and preserves approximately nominal marginal variance. Thus signal power is not demonstrated under the real time/scan discrepancies.
- **P1:** `239` rows contain **238 unique stars**; one bright star also enters the elevated-RUWE regime. These are not three independent cohorts.
- **P1:** internal parallax splits measure repeatability, not absolute bias, acceleration-tail coverage or orbital specificity. Elevated-RUWE dispersion establishes model/error inadequacy; it does not identify orbital/blend residuals uniquely.
- **P1:** `1.24×/1.33×` dispersions indicate inflation requirements, not a fully calibrated covariance model or universal physical “floor.” Catalogue agreement shares Gaia observations.
- **P1:** the difficult null family has **2/150**, with Wilson upper limit **4.73%**. This **does not fail the registered pooled criterion**, but prevents interpreting pooled 0.33% as a worst-case operational FPR.
- **P1:** high-SNR long-period recovery is weaker: for true periods **400–1800 d**, **33/52 detections** recover period within 10%. Seven-parameter baseline absorption, coarse frequency/eccentricity grids and aliases constrain orbital interpretation. “Exact” describes the evaluated Keplerian basis, not global optimization.
- **P1:** SNR means `a₀/median(transit σ)`, not fitted detection significance. Power averages over the chosen injection distribution.
- **P1:** van Maanen cells contain only **25 trials**: 23/25 has exact 95% interval approximately **74–99%**; 25/25 has lower bound **86%**. A non-detection alone is not a calibrated companion exclusion.
- **P1:** retained trials omit injected orientation/phase and complete scan arrays; random streams depend on worker partitioning.

**Exact missing standalone gate:** freeze the intended operating domain and validate the unchanged detector on **disjoint, independently adjudicated real nulls and known-orbit systems**, including bright gating and additional sky regions. Evaluate the same threshold under empirical correlated residuals, with predeclared FPR/power criteria. Existing simulations can support a **simulation-validated detection utility**, not the requested qualified real-star scope. See [trial implementation](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/21_p3_gate2ab_aenfree_calib_and_prod_orbits.py:87).

**Gate P2-C — failed classifier; conditional inconsistency diagnostic survives.**

| Claim | Verdict | Finding |
|---|---|---|
| General triple-classifier qualification failed | **SUPPORT** | Literature recall **4/40**, OR **0.41**; registered recall, OR and specificity requirements are unmet. |
| All 710 pairs are fresh unseen holdout | **REJECT** | **297** reuse Phase-2 H1/H2 pairs; only **413** are new relative to those sets. |
| Labels are entirely independent external truth | **DOWNGRADE** | Literature is external; Gaia astrometric NSS labels share processing/data, and RVS proxies are ambiguous. |
| Distant two-body inconsistency is a useful interpretation | **SUPPORT WITH CAVEAT** | Conditional diagnostic under adopted masses, accelerations and error assumptions. |
| Exact `s>100 AU` filter and proven averaging mechanism | **REJECT** | Post-hoc boundary and untested causal explanation. |

- **P0:** **3/14** quiet-RV controls trigger; its Wilson upper confidence bound is approximately **48%**, exceeding the registered **22%** requirement. Quiet spectroscopy does not certify two-body negatives.
- **P0 for rescue as a qualified veto:** `PAIR_M1 m₂` still derives from accelerations. Independent literature labels repair label circularity, but do not make the diagnostic’s mass budget independent. ESA explicitly documents that derivation. [ESA mass processing](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4nss/sec_cu4nss_masses/ssec_cu4nss_masses_processing.html).
- **P1:** fresh-only pairs still perform poorly: **3/18** literature positives trigger. This supports failure, while correcting the claimed 710-object blindness.
- **P1:** MSC/SB9 matching uses a fixed **5″** radius without epoch/proper-motion propagation or retained association adjudication. An SB9 association does not automatically establish an additional inner component.
- **P1:** HGCA was not implemented; registered RVS amplitude and clean-RV definitions changed. NSS `Orbital` labels are not fully independent spectroscopic truth. RVS blending remains a plausible confounder, not proven for every flagged pair.
- **P1:** independent Gaussian MC draws omit joint covariance and asymmetric mass distributions. Error doubling and 100,000 draws reduce neither model misspecification nor covariance error. Geometric cuts remain uncertainty-unaware.
- **P1:** comparisons of trigger/non-trigger Γ and angle distributions partly restate the selection rule. All **86** pairs above 100 AU trigger, but **32/118 triggers lie below 100 AU**. This does not establish a universal physical boundary.
- **P1:** short-period averaging requires inner-period and finite-baseline response analysis; the matched catalog fields do not demonstrate it. A ≈500-fold measured/expected acceleration ratio is not automatically “500× below sensitivity.”

**Q1 governance:** retain the combined record and its failure history. Describe distant `Dyn_OR` use as a **conditional Newtonian two-body-consistency warning**, pending independent masses, covariance calibration and follow-up. A failed triple gate cannot qualify a post-hoc rescope.

**Gate P1-A — measured links, incomplete population transport.**

| Claim | Verdict |
|---|---|
| QSO and WB differential means reproduce | **SUPPORT** |
| Red calibration coverage substantially improved | **SUPPORT** |
| Registered external-QSO purity gate completed | **REJECT** |
| Complete, zero-extrapolation ZP chain established | **DOWNGRADE** |
| `−1.50 ±5.99 μas` is a validated target uncertainty | **DOWNGRADE** |
| External-ZP-conditioned MW-anchor rescaling gives 73.76 | **SUPPORT WITH CAVEAT** |
| Fully external H₀ measurement with validated full-ladder ±1.33 | **REJECT** |

- **P0:** Milliquas/SDSS external identification was explicitly registered but not performed. Zero proper motion does not establish QSO purity.
- **P0:** the telescoping sum requires matched populations at its intermediate nodes. Actual medians differ markedly: QSOs **G≈20.15, colour≈0.77**; bridge faint endpoints **18.43, 2.54**; bridge bright endpoints **15.17, 1.43**; bright-WB secondaries **15.95, 1.94**. Shared magnitude intervals do not establish equal weighted residual biases.
- **P0:** Cepheid weighting uses four **colour bins only**, not joint magnitude–colour–sky matching. Broad red coverage does not demonstrate conditional calibration throughout Cepheid parameter space.
- **P0 for quoted uncertainty:** quadrature assumes independent links and a universal 5 μas spatial term. Shared stars, sky structure, within-pair covariance, selection and colour transport require an explicit covariance/transfer model.
- **P1:** QSO coverage is **10/12 pixels**, not 12. The **8.87 μas** scatter neither validates 5 μas nor automatically equals the uncertainty of the weighted target mean. ESA describes magnitude-, colour-, position- and environment-dependent systematics, not a universal transferable floor. [ESA systematic errors](https://gea.esac.esa.int/archive/documentation/GDR4/Data_processing/chap_cu3ast/sec_cu3ast_results/sec_cu3ast_syst.html).
- **P1:** PM filtering omits PM covariance; independent subset clipping changes effective populations. The colour split motivates explicit transport analysis; adding an arbitrary 5 μas sensitivity term does not calibrate it.
- **P1:** the sign is implemented consistently: `zp_off = −(4.33−0.68−2.15)≈−1.50`. The problem is transport, not arithmetic.
- **P1:** H₀ uses fixed period/metallicity slopes, local Hessian errors, linearized common-ZP propagation and a **0.90** quadrature ladder term. This is an approximate MW-anchor rescaling; full ladder covariance was not fitted.

**Standalone bright-ZP qualification requires:** external QSO identification; matched/reweighted bridge endpoints; demonstrated joint target support; spatial/shared-object covariance propagation; and a frozen independent validation against parallaxes or distances not derived from the same Gaia calibration. Current evidence remains `PROVISIONAL`.

**Gate P1-B — general enrichment rejected, universality unresolved.**

| Claim | Verdict |
|---|---|
| Registered general-orbit enrichment gate failed | **SUPPORT** |
| Exactly zero alias excess throughout Gaia DR4 | **DOWNGRADE** |
| Enrichment is confined exclusively to extreme dark companions | **REJECT** |
| Four-window bulk contamination veto is qualified | **REJECT** |

- **P0 for general contamination classification:** window membership is not independently established contamination truth. Substantial true-orbit losses occur: **20.44%** of spectroscopic/eclipsing controls are flagged.
- **P1:** one-sided Fisher `p>0.43` is not an equivalence test. Nevertheless, approximate OR intervals constrain the proposed enrichment: low-SNR **0.876 [0.765,1.004]**; Alternative **1.033 [0.769,1.389]**.
- **P1:** the 20.4% geometric value assumes log-uniform periods; it is not a universal astrophysical null. Period distributions and selection differ between solution classes.
- **P1:** 48 sampled shards cover **10/12 base pixels**. Source-level deduplication can discard additional solution rows; only listed development IDs are excluded.
- **P1:** **three** unseen dark candidates cannot confirm, reject or establish exclusivity of dark-tail enrichment.

**Closure P3 — a large residual contrast, not definitive causal closure.**

| Claim | Verdict |
|---|---|
| Saved analysis produces 12.7× contrast | **SUPPORT WITH CAVEAT** |
| Identical brightness and identical raw-epoch processing | **REJECT** |
| Convection distinguished from chromaticity | **REJECT** |

- **P0:** controls use `σϖ√(N/2.2)` as a transit-noise proxy. Parallax uncertainty depends on design geometry and covariance; this conversion is neither exact nor a demonstrated upper bound. Comparing it with raw Mira residuals does not validate the quoted physical RMS ratio.
- **P0:** matching uses **G only**, not transit count, colour, scan geometry, actual gating or brightness excursions. Low-RUWE control selection also conditions on astrometric quietness.
- **P1:** median `|ΔG|=0.18` is approximate matching; the matched set is not specifically the red-giant subset. Bright `BP−RP≥1.2` controls do not match Mira colours 4–7.
- **P1:** `24` does not deliver the registered new BIG_SRV photometry. `C_sky p≈0.091` remains non-detection; nonlinear chromaticity and residual-projection effects remain unresolved.

See [control estimator](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/24_p3_close_prog3_and_prog4.py:49).

**Closure P4 — exploratory model comparison, not definitive gravity qualification.**

| Claim | Verdict |
|---|---|
| Recorded isolation counts and ratio shift | **SUPPORT WITH CAVEAT** |
| Exact full-radius isolation | **REJECT** |
| Vector kicks now permit cancellation | **SUPPORT** |
| Exact selection/noise-consistent likelihood | **REJECT** |
| Calibrated Newton/QUMOND probabilities and 84% power | **DOWNGRADE** |
| Definitive physical closure | **REJECT** |

- **P0:** cone radius is capped at **0.20°**; **4/183 wide pairs** require larger radii. A midpoint-centered cone also fails to cover the union of full component-centered search regions.
- **P1:** failures default to clean; truncation is not enforced as failure; planar neighbor distances mishandle spherical/wrap geometry. Catalog queries cannot exclude undetected companions.
- **P0:** cleaning is asymmetric: wide contaminants are removed, while contaminated controls remain in the denominator and likelihood sample.
- **P0:** likelihood and generator differ. Likelihood uses bin-median circular speeds for kicks and scales entire mixtures; mocks use per-object speeds and differently scaled kicks. Only mocks include noise and the historical selection.
- **P0:** `abs(v+Gaussian)` is not 2D proper-motion error convolution. Historical and DR4 errors are assumed independent; historical errors are approximated as `1.6×DR4`. A fixed normalized 2.2 cut is not exact catalogue reconstruction. The source catalogue is **EDR3**. [El-Badry catalogue paper](https://arxiv.org/abs/2101.05282).
- **P0 for “exact QUMOND”:** a hard-coded scalar boost is a surrogate, not external-field-dependent orbital dynamics.
- **P1:** quoted “lnL” includes a mass-prior penalty. Mock masses are plug-in fits, not draws from that prior. Fixed eccentricity bins, exponential kicks and contamination templates lack nuisance uncertainty.
- **P1:** discontinuous histograms and unchecked single-start optimization require numerical stability validation. A +22 comparison changing sample and model does not isolate the kick improvement.
- **P1:** 150 mocks imply approximately **0.02** Monte Carlo SE near `p=0.06`; 84% power is conditional on this generator.
- **P1:** low fitted mass scales identify tension, not uniquely a mass–luminosity polynomial error.

**Registry disposition.**

- The live ledger has **82 entries**; inspected hashes/links are consistent. `DEAD-43` and `DEAD-44` already belong to quantum-computing records. **Do not overwrite or reuse them.** Allocate available IDs under the registry lock.
- Record the triple dead end as **failure of the frozen general triple classifier on this externally associated sample**, preserving reuse and label caveats. Exclude the unproven averaging mechanism.
- Record the alias dead end as **failure of the frozen bulk period-window filter to achieve registered enrichment**, preserving its ≈20% true-orbit rejection cost. Exclude dark-tail exclusivity.
- Register proposed standalone methods with parent links and explicit provisional boundaries. Synthetic/internal evidence must not be relabeled confirmatory external replication to trigger promotion.

**No project diary, audit file or registry entry was written: this session permits read-only filesystem access.**