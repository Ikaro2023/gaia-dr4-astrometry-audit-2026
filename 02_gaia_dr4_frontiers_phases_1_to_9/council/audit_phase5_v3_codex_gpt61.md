**Q1 — YES.** `gaia_dr4_aenfree_eccentric_epoch_search_v3` satisfies all five frozen numerical qualification clauses and may be promoted to **`QUALIFIED`**, subject to the mandatory claim boundaries below. This qualifies the documented detection utility; it does not establish uniform performance throughout every part of its nominal envelope.

**Q2 — YES.** Preserve `v2.1` as a **completed, failed pre-registered qualification attempt**:

- V2: pooled all-period triggers `10/372 = 2.69%`, exceeding `2.5%`; bright subset `5/72 = 6.94%`. Its pooled in-scope rate passed.
- V3: `8/300 = 2.67%`, with Wilson upper bound `5.17%`; both limits failed.
- Preserve the V1/V4/V5 passes alongside those failures. Neither promote nor omit this attempt.

Independent filesystem verification supports these rulings:

| Check | Result |
|---|---|
| Manifest SHA-256 | **18/18 matched** |
| Post-lock diffs | **0 bytes** for all four reported validation scripts; also zero for the v3 lock and engine/library |
| Prior-star blacklist | **1,315 unique IDs; zero overlap** with the 484 archived v3 stars |
| Transit archive | **38,473 transits**, with matching per-star counts |
| Full offline replay | **1,084/1,084 trials reproduced**, all 23 worker-output columns matched exactly |
| Split-half replay | **1,254/1,254 per-star z values reproduced exactly** |
| Aggregate results and derived flags | Recomputed and consistent |

**Q3 — Required verbatim claim-boundary text**

1. > “QUALIFIED denotes satisfaction of the frozen v3 numerical qualification contract. Applicability requires non-NULL all_source_astrometry IPD amplitude <0.15 and multi-peak fraction ≤2, 8.5≤G≤16.0, k_sys=1.33, and ΔBIC_ecc>16.0. Blind searches additionally require astrometry_origin='all_source_astrometry', finite parallax, RUWE<1.20, exclusion from all three specified NSS tables, and at least 30 usable collapsed AGIS transits. Operational candidate periods are restricted to 10–400 days. Qualification attaches to the frozen engine and complete search procedure.”

2. > “The v3 non-NSS validation sample contains no stars between G=10.998392 and G=11.639297. Performance in this gap is unvalidated extrapolation; the nominal 8.5–16.0 interval must not be described as continuously or uniformly empirically validated. Bright G<8.5 stars are outside scope.”

3. > “V2 measures the candidate trigger rate among selected non-NSS sources, not a verified-single-star false-positive rate. Source 5941365600765264128 remains an unconfirmed candidate and remains counted. V3 measures false positives under the specified synthetic systematics model: 4/300, Wilson 95% interval 0.52–3.38%. Neither result establishes a universal or ≤1% false-positive rate.”

4. > “V4 comprises 300 injections into 300 distinct empirical-residual hosts; 167 injections satisfy SNR_eff≥2.5. Detection power is 163/167=97.6%. Exact period recovery is conditional on detection: 149/163=91.4%, comprising 77/83 Mid and 72/80 Clean recoveries. Joint detection and correct-period recovery is 149/167=89.2%. Detection uses the all-period threshold; two detected Clean injections return periods outside the operational 10–400-day interval. These are aggregate results for the specified injection distribution, not population completeness guarantees.”

5. > “V5 uses preselected significance>15 NSS orbits. The IPD-clean sample gives 41/41 detections and 39/41 correct periods, but only five objects also satisfy RUWE<1.20: these give 5/5 detections and 4/5 correct periods. This small subset does not independently establish high period-recovery accuracy or threshold-level sensitivity throughout the blind-search population.”

6. > “Split-half dispersion passes the frozen tolerance and is consistent with conservative uncertainty inflation in the sampled faint stratum. It does not establish complete uncertainty calibration for every source or magnitude bin.”

7. > “Hashes and local git history establish internal consistency and reproducibility, without external timestamp authority or independent proof of a single execution. Binary archives are locally untracked but manifest-bound. The script selects 24 shards; the consumed-star archive represents 23 shards across all 12 base pixels. Replay verifies the collapsed transit inputs; raw CCD collapse, original TAP responses, and catalogue membership were not independently re-fetched.”

The review is complete. Repository and ledger files were unchanged. The requested persistent diary could not be written because this session permits filesystem reads only; the review trace is retained in this conversation.

