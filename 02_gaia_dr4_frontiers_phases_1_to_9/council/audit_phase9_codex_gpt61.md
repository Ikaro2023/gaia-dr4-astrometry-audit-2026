**Q1: `gaia_dr4_bright_red_zp_chain_v5` MUST remain `PROVISIONAL` (`DEVELOPMENT_REVIEW`).** I independently reproduced `Z1=True, Z2=False, Z3=True, Z4=True, Z5=True`, hence `ALL_5_GATES_PASS=False`. The passing gates do not override Z2.

**Q2: The frozen-file, manifest and disjointness checks passed. The full offline computation reproduced every metric and gate exactly.** Because this sandbox prohibits filesystem writes, I intercepted only the requested output stream into memory; a physical temporary-file write was not tested.

**Q2 — independently verified evidence**

The audited HEAD was `6b3a4083a231f481e15125773699cdab8bd2bcee`, whose direct parent is the specified lock commit `5f5151b407f83c6b58a1e62d265aeb7b46993152`.

| Check | Independently observed result |
|---|---|
| `git diff` against lock, all 12 frozen assets | **0 bytes** |
| Frozen assets against lock’s SHA-256 values | **12/12 working files and 12/12 direct lock-commit blobs passed** |
| Lock JSON against lock commit | **0-byte diff** |
| Every entry in `MANIFEST_P9.sha256` | **21/21 working-file hashes passed** |
| Every manifest entry read using `git cat-file blob HEAD:<path>` | **21/21 Git-blob hashes passed** |
| Working-file bytes versus corresponding HEAD blobs | **21/21 identical** |
| Line endings | All five manifested text files, plus the manifest itself, have **zero CRLF**; no BOM in the five text assets |
| Tracked working-tree changes after audit | **None** |

LF is a meaningful property of the text assets; Parquet and PNG files are binary. Their exact byte equality, rather than a line-ending assertion, was verified.

The lock JSON hash is `3918db01068558365ec56c6cb9babf01161bb990e87c49819b4768c0d185f216`. The execution-script hash is `0153f58aeb98e33b5ce3169a67590e0694661b20c9bd7b57c4409f956f5bc95c`.

I independently constructed integer `source_id` sets from all four blacklist Parquets, both from working files and from direct Git blobs. Their row counts are 24,440; 51,286; 39,475; and 19,685, with a deduplicated union of **127,495**.

| New bridge dataset | Raw rows / unique IDs | Intersection with prior union |
|---|---:|---:|
| Eight new GCs | 17,316 / 17,316 | **0** |
| New LMC fields | 23,263 / 23,263 | **0** |
| New SMC fields | 59,264 / 59,264 | **0** |

All three pairwise intersections between these new datasets were also **zero**, in both representations. This establishes disjointness of the specified bridge samples; it does not establish independence of their calibration systematics or of reused upstream anchors.

I executed the complete `--offline --out <temp_path>` CLI flow under a read-only harness. The harness captured the output in memory, suppressed directory creation only after confirming the directories already existed, and blocked unexpected writes and network connections.

The recursive comparison covered **810 scalar leaves, including 755 numerical values and 15 booleans**. Its only difference was `meta.run_utc`. After replacing that timestamp, the **entire 34,206-byte JSON was byte-identical** to the committed result:

```text
SHA-256 cd6c02e472c694eaa57e442b3a26ceb7e2afd911cfcf59641c36e111158d2450
```

No prior Phase-4/6/7/8 result JSON was read during replay. A second execution compiled both frozen Python source files directly, avoiding project bytecode caches, and produced the same exact result. I also independently re-evaluated all five gate predicates from their primitive metrics.

Git ancestry and recorded timestamps support the stated lock-before-recorded-result sequence. They do not independently prove that no earlier execution or preview occurred.

**Q1 — scientific assessment**

**(a) The QSO result is reproducible, with a narrower interpretation than “the Gaia DR4 zero point.”**

I independently recomputed the pixel estimator as **`+1.0270278 ± 0.5734653 μas`**, with `χ²/dof=0.9888741`. This is a residual **after subtracting `tentative_parallax_bias`**, for the selected, PM-filtered and clipped QSO sample.

All 12 base pixels are represented, but the estimator is inverse-variance weighted, not equally weighted across the sky. Equal-pixel weighting gives the reported `+1.14 ± 0.68 μas`, a useful sensitivity check. Twelve coarse pixels and a near-unity χ² do not establish sub-μas accuracy for arbitrary sky positions, magnitudes or populations. ESA documents magnitude-, colour-, position- and environment-dependent parallax systematics. [ESA DR4 systematic-error documentation](https://gea.esac.esa.int/archive/documentation/GDR4/Data_processing/chap_cu3ast/sec_cu3ast_results/sec_cu3ast_syst.html)

Two reporting corrections are required:

- **8,469 is a raw pixel count.** The reported analysis’s per-pixel clipped counts range from **1,936 to 8,174**. Their sum is 56,361; the independently pooled clipping retains 56,284. These estimator memberships differ.
- The difference from Northern Milliquas cannot be attributed uniquely to Northern sky coverage. The selections and magnitude estimators differ, and I found **98 shared IDs in the raw catalogues**. A naïve comparison is approximately 2.4σ, not a calibrated independent-catalogue significance.

Thus the supported finding is a near-zero selected-QSO residual with broad sky coverage, not a universal stellar calibration.

**(b) The local closure and PM sensitivity results reproduce, but do not constitute independent validation of both sides of the chain.**

The locked calculations reproduce:

| Closure | Gap | Locked significance |
|---|---:|---:|
| LMC | `+0.3052 ± 2.2054 μas` | `+0.1384σ` |
| SMC | `+3.6940 ± 3.9807 μas` | `+0.9280σ` |

However, the observed Mid offset and predicted Mid offset share the **same Mid stars**. Schematically,

\[
(M-\varpi_{\rm EB})-[Q+(M-F)]=F-Q-\varpi_{\rm EB}.
\]

The actual Mid and bridge field weights differ, so cancellation is incomplete, but this remains a dependent closure diagnostic. The code adds their variances without the shared-Mid covariance. A fixed-weight diagonal approximation correcting that covariance gives approximately **0.140σ and 0.939σ**; it does not reverse either pass. It is not a full spatial-covariance treatment.

“Floor-free” accurately means that the calculation adds no 5.85 μas term. It does **not** demonstrate that spatial covariance, population depth, or the transfer from a 12° QSO patch to the stellar fields is negligible.

The SMC EB uncertainty also needs correction in scientific reporting: **0.12 μas includes only the statistical distance uncertainty**. Graczyk et al. report `62.44 ± 0.47(stat.) ± 0.81(syst.) kpc`, corresponding to approximately **0.24 μas total**. The paper explicitly describes substantial depth and inclined structure. This correction is numerically small here, but must be disclosed. [Graczyk et al. (2020)](https://arxiv.org/abs/2010.08754) The adopted LMC `0.22 μas` approximately includes both published uncertainty components. [Pietrzyński et al. (2019)](https://arxiv.org/abs/1903.08096)

The aggregate tight-PM shifts—approximately **−0.02, −0.130 and +0.122 μas**—are valid sensitivity results. They are not contamination bounds. For example, **M71 alone shifts by about +1.96 μas**, despite the small aggregate GC shift. Nor do colour cuts establish spectroscopically verified “0% contamination.”

**(c) The bridge split is suggestive, conditional evidence; its cause and discovery significance are not established.**

The exact Phase-9 contrast is:

```text
−6.0981198 ± 2.2916444 μas = −2.6610236σ
```

It therefore fails the locked `<2.5σ` requirement without ambiguity.

Using the stored Phase-8 primitive measurements, I obtain:

```text
Phase 8: −2.6665429 ± 1.2627240 μas
Fixed inverse-variance P8+P9 combination:
         −3.4657641 ± 1.1059458 μas = −3.1337558σ
```

The specified combination supports **nominal 3.13σ**, not an unexplained `3.1–3.4σ` range. Any 3.4σ value requires a separately identified estimator and uncertainty prescription.

The repeated sign across disjoint stars supports further investigation. It does not isolate chromaticity from metallicity, luminosity, extinction, spatial calibration, selection or population geometry. Adaptive development and multiple comparisons prevent treating 3.13σ as a calibrated discovery significance. The joint Phase-9 bridge’s `χ²/dof=3.66` also argues against claiming a demonstrated universal bridge value.

**Two additional adversarial findings require correction**

The P7/P8 reconciliation’s “exact subset sampling fluctuation” interpretation is unsupported. In [script 60, line 535](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/60_p9_zp_v5_blind_replication_qualified.py:535), membership is tested against raw P8, but the comparison uses locally PM-filtered P8. **119 of the 601 raw-intersection P7 stars are absent from that comparison sample**; 119 remain absent after the respective clipping. Consequently, the variance subtraction at line 543 is not justified by its claimed nested-subset identity. `TOP` selection also does not establish random sampling. The descriptive means reproduce; the claimed explanation needs revision. This diagnostic does not alter Z1–Z5.

The numeric **5.85 μas floor is inherited empirically**: [script 27, line 72](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/scripts/27_p3_final_remediation_and_manifest.py:72) attributes it to earlier ten-pixel scatter. It should not be presented as a universal ESA-prescribed floor. ESA reports sample- and angular-scale-dependent systematics. [ESA documentation](https://gea.esac.esa.int/archive/documentation/GDR4/Data_processing/chap_cu3ast/sec_cu3ast_results/sec_cu3ast_syst.html)

**Mandatory verbatim manuscript caveats**

The following six sentences are copied exactly from the [Phase-9 lock](C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207/pre_registration/PHASE9_ZPV5_STANDALONE_LOCK.json:34):

> All SH0ES H0 numbers are fixed-ZP sensitivity figures only, never standalone H0 measurements.

> Quoted absolute ZP uncertainties remain conditional on the adopted 5.85 uas ESA DR4 spatial covariance floor.

> Matched apertures cancel field-constant systematics but do not guarantee exact cancellation of sub-degree spatial gradients across non-zero Mid-vs-Faint weighted centroid offsets (explicitly reported per field).

> Stassun+2016 comparison remains conditional on detached-EB bolometric calibration (with unclipped and MAD-clipped sensitivity reported side-by-side).

> Z2 establishes statistical compatibility under stated tolerances, not a formal sub-2 uas equivalence bound for white dwarfs (note residual WB delta_nu_eff excess +2.50s from Phase 8).

> Adaptive development history (ZP-v1 -> ZP-v2 -> ZP-v3 -> ZP-v4 -> ZP-v5) remains explicitly disclosed.

**The fifth sentence must not stand as an achieved Phase-9 conclusion.** Require these additional caveats verbatim:

> “In Phase 9, Z2 failed: the new-GC minus new-LMC bridge contrast is −6.10 ± 2.29 μas (−2.66σ), exceeding the locked 2.5σ threshold. ALL_5_GATES_PASS is False. The method remains PROVISIONAL (DEVELOPMENT_REVIEW); no QUALIFIED promotion or population-independent bridge equivalence is established.”

> “The QSO result is a selected-sample residual after subtraction of tentative_parallax_bias. Coverage of all twelve base pixels does not establish uniform sky weighting or universal sub-microarcsecond calibration accuracy.”

> “The local Magellanic closure shares Mid-star measurements between its observed and predicted terms. Its quoted significances use the locked uncertainty prescription and do not establish absence of spatial covariance or population-depth effects. Small aggregate tight-PM shifts are sensitivity results, not upper bounds on foreground contamination.”

> “The fixed inverse-variance combination of the reported Phase-8 and Phase-9 contrasts is −3.47 ± 1.11 μas, nominally 3.13σ under the adopted independence and uncertainty assumptions. This is suggestive evidence of a bridge difference, not an isolated chromatic effect or a multiplicity-adjusted discovery.”

> “The adopted 5.85 μas term is an inherited empirical uncertainty allowance, not a universal ESA-prescribed covariance floor. The SMC EB uncertainty used in the locked calculation omits the published systematic distance component.”

No project files were written. The read-only restriction also prevented saving the requested durable diary; this response and its tool transcript constitute the audit record.