**Ruling: NO.**

**Verification note:** I tried to read `pre_registration/PHASE5_V3_REPLICATION_LOCK.json`, `scripts/42_p5_v3_untouched_frozen_replication.py`, and `results/p5_v3rep_frozen_replication.json`, but every shell command returned empty output. I have not independently checked any number. This ruling rests on the dossier's own statements, and those are enough to decide it.

## Why NO

1. **The locked criterion failed.** The dossier says script `42` was locked at `97664b1` with a 0-byte post-lock diff. It also says that script tested `u95 <= 5.0%` per sub-band and that `ALL_5_CLAUSES_PASS` evaluated `False`. In a pre-registered confirmatory replication, the locked boolean is the outcome. Calling the per-sub-band test a "disclosure" and leaning on pooled V2 changes the criterion after seeing the data. That is the exact move pre-registration is meant to prevent. The "frozen bound" column in §2 even lists "Strict `u95 <= 5.0%` per sub-band" as the bound.

2. **The combined two-stratum re-binning is post hoc.** The `[8.5,11.0)` / `[11.0,16.0]` regrouping that passes (`u95` = 3.03% / 2.38%) was not the locked partition. It was chosen after the 3-way split failed. It cannot rescue a confirmatory failure.

3. **The trigger rate did not replicate.** It went from `1/418` to `8/403`, a roughly 8× increase (Fisher p = 0.019). The explanation offered, "real sky/field variation in undiscovered sub-NSS companions," is untested. An equally live explanation is that V2 is unstable on fresh data. Pooling to `9/821` hides that disagreement instead of resolving it.

4. **This is the second consecutive failed locked boolean.** v2.1 returned `ALL_5_CLAUSES_PASS=False`, which led to a re-lock as v3. Now v3-rep returns `False` and is being argued through. Each step is understandable, but together they form a garden-of-forking-paths pattern. A QUALIFIED label should not absorb that.

## What did hold up

V1, V3 (`2/300`, `q99 = +14.10 < 16.0`), V4 (`174/180`), and V5 (`51/51`) replicated cleanly on a disjoint holdout, and the `11.00–11.64` gap is now covered. The method's sensitivity and null calibration look sound. Only the false-trigger stability on real non-NSS stars is unconfirmed.

## Path to YES

- **Option A: record the honest outcome.** Leave the ledger status below QUALIFIED, for example "PROVISIONAL / replication partially failed," and record the result verbatim:
  > "Untouched 6th-holdout frozen replication (`97664b1`) returned `ALL_5_CLAUSES_PASS=False`: per-sub-band V2 `u95` exceeded 5.0% in `[8.5,11.0)` (3/133, u95 = 6.42%) and `[11.0,12.5)` (3/126, u95 = 6.77%). Non-NSS trigger rate differed between holdouts (1/418 vs 8/403, Fisher p = 0.019); cause unresolved. Pooled and two-stratum figures are post hoc and non-confirmatory."
- **Option B: run a new confirmatory test.** Pre-register a 7th disjoint holdout before running it. Fix the V2 partition and sample sizes in advance, sized so a true ~1–2% rate can actually achieve `u95 <= 5%` per stratum. At N≈130, even 3 triggers fails, so the 3-way design was underpowered for its own criterion. Optionally, add a pre-specified follow-up of the 8 v3-rep triggers, such as RV, NSS cross-checks, or imaging, to test the sub-NSS-companion hypothesis directly. Promote only if that locked boolean returns `True`.

If the council chooses to promote anyway, the verbatim caveat above must go into the ledger entry, and the entry must state that promotion overrode a failed pre-registered criterion.
