# Blind Adversarial Audit: Gaia DR4 Frontiers Phase-4

**Scope limitation:** None of my repository commands returned output in this session. That covers git log/diff, manifest `sha256sum -c`, lock-file reads, parquet re-analysis, and the faint-bridge WLS refit. So I have not independently reproduced any number. These rulings rest on the dossier's internal consistency and the git status snapshot taken at session start. Treat every "verified" claim below as unverified until the checks in §5 are run.

---

## Q1: Promote `aenfree_eccentric_epoch_search_v2` to QUALIFIED?

**Ruling: CONDITIONAL YES for false-positive control. NO for qualification as a whole until the in-envelope sensitivity gap is closed.**

**What is sound:**
- The envelope was derived from the v1 failure. It was then locked (`3fbdf2e`) and tested on a fresh, disjoint holdout of 302 stars. This is the correct way to fix a post-hoc discovery.
- 2/302 all-period (upper 95% bound 2.38%) and 1/302 in-scope pass both pre-registered bounds: point estimate ≤2.5% and upper CI ≤5%.

**Blocking defect: sensitivity was never demonstrated inside the v2 envelope.**
- **Known-orbit recall is out of envelope.** By your own caveat, 0/22 of the v2 known NSS orbits satisfy `ipd_clean`, because `ipd_gof_harmonic_amplitude` is NULL. The 22/22 and 43/43 figures therefore validate recall entirely outside the declared envelope.
- **Those orbits are a biased test anyway.** NSS orbits are pre-selected high-SNR detections, so 100% recall says almost nothing about power near threshold.
- **Injection power came from v1 hosts.** Those hosts were not IPD-filtered, so in-envelope power is inferred, not measured.
- **Fix:** pre-register and run empirical-residual Kepler injections on the 302 v2 holdout stars. This is cheap, and it closes the gap without post-hoc circularity.

**Further conditions that must appear in the ledger entry:**
1. **NULL-handling rule.** The envelope as locked cannot be evaluated when `ipd_gof_harmonic_amplitude` is NULL (`astrometry_origin != all_source_astrometry`). Your proposed workaround is to look the value up in `all_source_astrometry` or fall back to `ipd_frac_multi_peak <= 2`. That is a new, un-pre-registered envelope rule. Record it as a v2.1 amendment. It must not be described as part of what v2 validated.
2. **Bright stratum.** The bright stratum alone, 0/65, has an upper bound of 5.58%, which exceeds 5%. Qualification applies to the pooled envelope only; no stratum-level bright claim.
3. **Trigger `6520372340925079680`.** Remove "almost certainly a real sub-NSS binary". It is an unconfirmed false positive until there is RV or other external evidence. It was correctly counted as a false positive, so keep it that way in the prose.
4. **v1 post-hoc numbers.** Never cite the v1 post-hoc 0/229 IPD-clean figure as supporting evidence. v2 alone carries the claim.

---

## Q2: Keep `bright_red_zp_chain_v1` PROVISIONAL and record the 3.2σ chromatic residual as a validated finding?

**Ruling: YES to PROVISIONAL. NO to "validated scientific finding".**

The 3.2σ result is a single, unreplicated measurement whose hypothesis was not pre-registered. Record it as a **candidate anomaly**. The main concerns:

- **Colour is confounded with magnitude.** At fixed G ≈ 18.4, BP-RP of the secondary tracks spectral type, distance, and companion mass. A two-regressor WLS with a non-significant G slope does not separate colour from correlated nuisance terms such as BP/RP blending in close pairs, excess-factor contamination, or residual errors in the existing DR4 correction model.
- **The extreme bins drive the slope.** The blue-WD bin (N=39, −37 ± 20 μas) and the reddest bin (N=112, +19.5 ± 12.8 μas) are both low-N and astrophysically distinct populations. You need:
  - the slope with these bins excluded;
  - the slope with χ²/dof-rescaled errors;
  - the slope from a robust (Huber) fit.

  The central three bins alone (−9.4, −0.5, +8.8) are suggestive but are not by themselves 3.2σ.
- **Look-elsewhere.** How many nuisance axes were examined? Colour, G, b, and the WD tail at minimum. Report a trials-corrected significance.
- **H₀ values.** Neither 80.52 nor 75.58 should appear in any summary as a result. They are sensitivity illustrations of a ~30 μas chain ambiguity, not measurements.
- **VLBI check.** The Groenewegen comparison has χ²/dof = 15. The quoted ±51 μas error is not a credible uncertainty, so the check is uninformative rather than "passing". Say that plainly.
- **File name.** `p4_gate_p1c_bright_zp_qualified.json` contradicts the verdict. Rename it, or add a top-level `status: PROVISIONAL`.

---

## Q3: Are M-1/M-2/M-3, W-1, G-1, Codex P0/P1 100% closed?

**Ruling: NO. They are substantively addressed but not 100% closed.** The caveats below must appear in the final report.

**M-1/M-2 (like-for-like controls): closed, with a definitional caveat.**
- A control RMS of 0.013 mas with an IQR starting at **0.000** implies the metric is an excess RMS, floored at zero after quadrature subtraction of formal errors. State the definition explicitly.
- The 42.8× ratio is a ratio against a zero-floored quantity and is numerically unstable. Report the absolute difference and the Mann-Whitney / Wilcoxon results instead. Those p-values are robust.

**M-3 (gate dependence): NOT closed. It is underpowered.**
- 1,338 of 1,582 transits sit at G < 7.5.
- The 8.8–10 bin has 1 star; the 10–11.5 bin has 3 transits; there are 0 transits at G ≥ 11.5.
- The window-class and gating boundaries above ~8.8 are effectively untested.
- ρ = −0.094 with p = 0.099 is "not significant", not "no effect".
- State: "gate-boundary dependence tested only across G ≈ 7.5; untestable above with this sample."

**W-1: closed procedurally.** Two caveats:
- The symmetric-cleaned ratio is 1.195 with 95% CI 1.017–1.479, which excludes 1 at roughly 2σ. "Inconclusive between Newton+triples and QUMOND" is correct, but the report must not imply the ratio is consistent with 1.
- The figure 1.176 comes from Wide_clean vs the full uncleaned Ctrl (N = 963). That comparison reintroduces asymmetric cleaning and must not be a headline number.

**G-1 / Codex P1 (governance): mostly closed, with two caveats.**
- **Self-asserted timestamps.** Commit timestamps and order are self-asserted. With no remote push or external timestamp (for example OpenTimestamps), history could be rewritten. Push the commits or anchor them externally.
- **Shard change mid-run.** `8a0d1aa` was committed "before script 30 *completed*". That means script 30 had already started on 12 shards. You must document, from logs, that no v1 outcome (ΔBIC values or trigger counts) was computed or viewed before the 12→24 shard change. Only the bright-single count may have been seen.

---

## Q4: Remaining provenance or overclaiming violations?

**Ruling: YES. Several, all fixable.**

**Provenance:**
1. **Untracked data and figures.** The dossier says the parquet tables and figures are "tracked in git". The session-start git status shows `data/` and `figures/` as **untracked**.
   - If `MANIFEST_P4.sha256` is committed, the hashes are tamper-evident. The files themselves are not under version control, though.
   - Correct the claim, or commit the files (git-LFS if they are large).
2. **HEAD mismatch.** The dossier states `HEAD = d5c2d25`. The actual HEAD is `426f34a`. Cite the correct commit.
3. **Audit blindness is compromised.**
   - `council/audit_phase4_codex_gpt61.md` sits untracked in the audited directory.
   - The dossier itself is advocacy-formatted ("PASS!", "!!", "MAJOR SCIENTIFIC FINDING").
   - A blind council should receive a neutral, numbers-only dossier, with the other auditor's output withheld.

**Overclaiming (remove or soften):**

| Claim | Problem | Fix |
|---|---|---|
| "MAJOR SCIENTIFIC FINDING" / "validated" (Q2) | Single unreplicated result, hypothesis not pre-registered | "candidate chromatic residual, 3.2σ nominal, unreplicated" |
| "almost certainly a real sub-NSS binary" | No external confirmation | "unconfirmed; counted as FP" |
| "100% externally spectroscopically confirmed" Milliquas | Milliquas is a literature compilation | "Milliquas type-Q classification" |
| "43/43 blind recall" as v2 support | Out of envelope; biased toward high SNR | Report separately as out-of-envelope |
| VLBI "passes" | χ²/dof = 15; uninformative | "uninformative at current precision" |
| "no gate spike" (P3-B) | Untested above G ≈ 8.8 | State the tested range |

---

## 5. Verification I could not complete (run before finalizing)

```
git log --oneline 139cd55^..HEAD
git diff --stat 3fbdf2e HEAD -- scripts/30b* pre_registration/PHASE4_V2_CONFIRMATORY_LOCK.json
git diff 0c7d56b 8a0d1aa          # confirm shard-count-only change
sha256sum -c pre_registration/MANIFEST_P4.sha256
```

Then:
- Refit the faint-bridge colour slope with (a) the χ²-rescaled SE, (b) a Huber fit, and (c) the BP-RP < 1.5 and ≥ 3.2 bins dropped.
- Recompute the v2 FPR directly from `data/p4_v2_*` with the envelope applied from the raw columns.

If you want, I can retry these checks. The tool calls this session returned nothing, so they may simply need re-running.
