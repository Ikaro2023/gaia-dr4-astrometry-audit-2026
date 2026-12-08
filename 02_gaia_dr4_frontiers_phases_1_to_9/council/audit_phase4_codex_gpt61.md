**Q1: NO. Q2: NO as worded—YES to `PROVISIONAL`, NO to a validated DR4 systematic discovery. Q3: NO. Q4: YES, material issues remain.**

I checked all 25 manifest hashes, historical script versions, locks, JSONs, parquet tables and figures; independently recomputed selected statistics and reconstructed Mira M0 fits from saved epochs. I did not repeat the complete acquisition or orbital-search campaign. These are review verdicts; I made no DDRA changes.

| Question | Binding ruling |
|---|---|
| Q1: Promote the exact v2 method to `QUALIFIED`? | **NO** |
| Q2: Retain ZP chain as `PROVISIONAL` **and** validate the claimed chromatic discovery? | **NO as a conjunction** |
| Q3: All named audit defects 100% closed? | **NO** |
| Q4: Any remaining provenance, registration or overclaiming issues? | **YES** |

**Q1 — The prospective trigger-rate gate passes; full qualification does not.**

The saved tables independently confirm:

- **302 unique candidate stars**, zero overlap with the preceding Phase-3/Phase-4 samples.
- **2/302** all-period triggers and **1/302** in-scope trigger, with the reported Wilson intervals.
- The `30b` script hash matches its bytes at `3fbdf2e`; its subsequent diff is empty.
- **22/22** known-orbit detections, **21/22** exact period recoveries.
- **Zero of those 22 positives passes the implemented IPD-clean selection.**

**Single blocking defect: preservation of real-orbit sensitivity under the frozen v2 selection has not been demonstrated.** The positive benchmark bypasses the selection defining the proposed method. Its `22/22`, and the combined `43/43`, validate the search engine on separately selected NSS stars; they do not establish recall of the complete v2 procedure. This is explicit in the [selection and positive-subset calculation](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/30b_p4_v2_ipd_clean_confirmatory_holdout.py:160).

A NULL harmonic amplitude supplies no evidence that the amplitude is below `0.15`. Substituting `ipd_frac_multi_peak <= 2` changes the envelope and requires its own validation. This matters because IPD harmonic amplitude can indicate real binary structure, as described in the [ESA data model](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_crowded_fields/ssec_dm_crowded_field_source.html).

Supporting evidence is substantial: the original power results reproduce, and an exploratory restriction of the v1 injections to the IPD-clean, `G>=5` subset gives **96/96 high-SNR detections**. That is useful transfer evidence, but it does not demonstrate the claimed preservation of real-positive selection.

Additional limits must accompany any eventual qualification:

- The v2 candidate sample contains **no stars between `G=8.5` and its clean-sample minimum, `G=10.998`**. It does not empirically cover the continuous advertised magnitude interval.
- Bright candidates cover **11/12 pixels**. Their `0/65` Wilson upper bound is **5.58%**. This does **not** fail the registered pooled criterion; it limits a separate bright-stratum claim.
- “Non-NSS” is not verified single-star truth. Report these as **candidate trigger rates**, with unknown companions retained in the counts.
- The 47.4-day trigger is an **unconfirmed orbital candidate**. “Almost certainly a real binary” exceeds the evidence.

Keep v2 **`PROVISIONAL`, with its prospective pooled trigger-rate gate recorded as passed**. Keep the v1 failure intact.

**Q2 — YES to `PROVISIONAL`; NO to the proposed discovery designation.**

I reproduce **`+16.606 ± 5.161 μas/mag`**, or nominal **`3.22σ`**, under the specified WLS model. However:

1. The actual fitted sample is **1,926 pairs**, after finite-value filtering and clipping—not 1,928.
2. The response is a **difference between two stellar parallaxes**. A secondary-colour coefficient does not uniquely locate the error in the faint component.
3. An exploratory sensitivity fit adding primary magnitude and colour changes the coefficient to **`+13.93 ± 5.79 μas/mag`**, nominal **`2.40σ`**.
4. The binned plot reuses the same observations; it is descriptive corroboration, not independent confirmation.
5. The QSO transfer remains an extrapolation across substantially different source populations.

The defensible finding is:

> **A reproducible, model-dependent colour association in the selected wide-binary parallax differences, with nominal local significance 3.22σ. Its attribution and transport remain unvalidated.**

The VLBI/HST comparison is both **underpowered and affected by unresolved cross-match errors**. Agreement within an inflated uncertainty is not an equivalence or accuracy demonstration. Retaining `PROVISIONAL` is therefore correct; neither H₀ chain is externally qualified by this check.

The [bridge regression](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/31_p4_gate_p1c_bright_zp_qualified.py:249) supports the sample association, not the stronger discovery wording.

**Q3 — Several concrete repairs succeeded; complete closure is rejected.**

| Audit item | Ruling and remaining limitation |
|---|---|
| **M-1: metric comparison** | **Partly repaired; NO to complete closure.** Controls now use actual epochs and the same family of excess-variance estimator. But `0.013 mas` is **noise-subtracted excess**, not total RMS. |
| **M-2: control selection** | **Explicit RUWE-cut defect repaired; NO to complete control validation.** Controls still come from a restricted shard/origin selection and do not match Mira colours or variability. |
| **M-3: gating/variability** | **NO.** The diagnostic was delivered, but it does not establish absence of gate effects. |
| **W-1: asymmetric cleaning** | **YES for the principal 183-versus-183 comparison.** Both sides are cleaned. The full-control comparison remains asymmetric. |
| **G-1 / missing execution-script lock** | **YES for binding the Phase-4 scripts to recorded revisions. NO to the stronger unchanged-protocol narrative.** |
| **Codex P0/P1 collectively** | **NO.** Physical attribution, selection-consistent model comparison and complete provenance remain unresolved. |

The decisive Mira corrections are:

- Controls occupy **11/12 pixels**, not 12/12.
- **27/61** control excess estimates are clipped to zero.
- Reconstructed Mira median **total M0 RMS is `0.683 mas`**.
- Matched controls have median **total M0 RMS `0.0532 mas`**.
- Their matched **M0-total/M0-total ratio is `12.83×`**.
- The published **`42.8×`** is an excess-estimator ratio, sensitive to its small denominator.
- Mira/control `C_sky` separation has **`p=0.222`**, not a significant contrast.

Thus, a large residual-scatter contrast survives. Its interpretation as convection remains unestablished. Mira catalogue colours span approximately **5.43–7.64**, while controls reach only **3.90**.

The gate analysis has **zero ungated transits**, only **one star** supplying the two faintest occupied bins, and tests brightness dependence after fitting brightness-dependent terms. A nonsignificant Spearman/Wilcoxon result is not proof of no calibration effect.

These distinctions follow directly from the [control estimator](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/32_p4_mira_raw_epoch_controls_and_wb_symmetric.py:33).

For wide binaries, I reproduce **`1.19528 ± 0.12242`**, CI **`[1.01730, 1.47938]`**, and Fisher **`p=0.18578`**. However, script `32` does **not** refit Newton/QUMOND likelihoods on this newly cleaned sample. Previous model probabilities cannot be transferred to it. Earlier generator/likelihood, noise and selection approximations remain limitations. **`INCONCLUSIVE` is appropriate.**

**Q4 — YES: the following require correction or explicit limitation.**

1. **Incorrect Git-state claim.** Current HEAD is `426f34a…`, following `d5c2d25…`. All **25 hashes match**, but **nine parquet files and four figures are untracked**. A committed manifest binds their expected bytes; it does not mean those files are themselves tracked or recoverable from Git.

2. **The “pure I/O” description is false.** `139cd55..0c7d56b` changes shard selection/count, candidate limits, and full-shard reads to **RG-0-only** reads. Those alter sampling or data coverage. Thresholds remaining unchanged does not make the patch transport-only.

3. **Sampling was revised after preliminary inspection.** The 37-bright-star observation motivated another selection revision. This can be legitimate, but requires an accurate amendment history. “Before completion” does not establish “before execution.” Local Git timestamps support chronology, not independently attested absence of prior runs.

4. **Incomplete reproducibility chain.** The manifest does not freeze all consumed raw epochs, query responses, shard inventories, upstream datasets, matched assignments or neighbour identities. The trial tables retain results, not every input needed to reproduce them.

5. **Overclaims remain in figures and prose.** Examples include “100% pure,” complete IPD-loophole closure, validated chromatic discovery, total-RMS terminology, and simplified Newton/QUMOND reference lines. The manifest also includes a **Phase-2-generated mock figure** without clearly distinguishing its historical scope.

6. **Statistical calibration is overstated.** Clause 1 specifies “approximately 1” without a numerical acceptance window. Repeated injections over 40 reused scan laws also do not supply 300 independent sky realizations.

None of these observations establishes misconduct. They do prevent the requested assertion that Phase-4 is procedurally and scientifically airtight.

The review and computation trail is retained in this conversation. The requested project diary could not be saved because this session permits filesystem reads only.