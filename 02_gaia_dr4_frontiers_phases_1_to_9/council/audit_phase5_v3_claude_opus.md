I'll verify the record on disk before ruling. First, the git trail, manifest hashes, and the lock/result files.


<invoke name="Bash">
<parameter name="command">cd "C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207" && git log --oneline -8 && echo "--- DIFF LOCK->HEAD ---" && git diff --stat 5a4696d HEAD -- scripts/39_p5_v3_final_qualified_holdout.py pre_registration/PHASE5_V3_PREREGISTRATION_LOCK.json scripts/p3_epoch_engine.py && echo "--- WORKTREE DIFF ---" && git diff --stat HEAD -- scripts/ pre_registration/ && echo "--- FILES IN LOCK COMMIT ---" && git show --stat --format='%H %ad %s' 5a4696d && echo "--- MANIFEST ---" && cat pre_registration/MANIFEST_P5_V3.sha256 && echo "--- VERIFY ---" && sha256sum -c pre_registration/MANIFEST_P5_V3.sha256 2>&1 && echo "--- ENGINE ---" && sha256sum scripts/p3_epoch_engine.py && echo "--- STATUS ---" && git status --short</parameter>
</invoke>

<invoke name="Bash">
<parameter name="command">cd "C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207" && cat pre_registration/PHASE5_V3_PREREGISTRATION_LOCK.json && echo "=== RESULTS ===" && cat results/p5_v3_final_qualified_holdout.json | head -c 20000</parameter>
</invoke>

<invoke name="Bash">
<parameter name="command">cd "C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207" && wc -l scripts/39_p5_v3_final_qualified_holdout.py && grep -nE "thr|k_sys|blacklist|ruwe|ipd_|phot_g|8\.5|16\.0|SNR_eff|in_env|envelope|seed|\[7:9\]|nss|period|P_ecc|0\.05|wilson" scripts/39_p5_v3_final_qualified_holdout.py | head -150</parameter>
</invoke>


<invoke name="Bash">
<parameter name="command">cd "C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207" && cat council/frontier_audit_dossier_prompt.txt | head -50; ls -la data figures results pre_registration</parameter>
</invoke>


<invoke name="Bash">
<parameter name="command">cd "C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207" && python -I - <<'EOF'
import pandas as pd, json
t=pd.read_parquet('data/p5_v3_all_trials.parquet')
print(t.shape); print(t.columns.tolist()); print(t.groupby('kind').size() if 'kind' in t else t.head())
tr=pd.read_parquet('data/p5_v3_consumed_transits.parquet')
print(tr.shape, tr['source_id'].nunique())
EOF</parameter>
</invoke>


<invoke name="Bash">
<parameter name="command">cd "C:/Users/OFFICE3/.gemini/antigravity/scratch" && mkdir -p replay_v3 && cd replay_v3 && cat > replay.py <<'EOF'
import sys, time, pandas as pd, numpy as np
repo=sys.argv[1]; sys.path.insert(0, repo+'/scripts')
import p3_epoch_engine as E, importlib, inspect
print(inspect.signature(E.production_eccentric_orbit_search))
tr=pd.read_parquet(repo+'/data/p5_v3_consumed_transits.parquet')
tt=pd.read_parquet(repo+'/data/p5_v3_all_trials.parquet')
real=tt[tt['trial_type'].isin(['real_nonnss','real_nss'])] if 'trial_type' in tt else tt
sids=[5941365600765264128]+real[real.get('is_nss',False)==True]['source_id'].head(3).tolist()+real['source_id'].sample(4,random_state=0).tolist()
for s in sids:
    d=tr[tr.source_id==s]
    r=E.production_eccentric_orbit_search(d, k_sys=1.33)
    ref=real[real.source_id==s].iloc[0]
    print(s, {k:(r.get(k),ref.get(k)) for k in ['dbic_circ','dbic_ecc','P_ecc_best','e_ecc_best']})
EOF
python -I replay.py "C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207"</parameter>
</invoke>


<invoke name="Bash">
<parameter name="command">cd "C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207" && python -I - <<'EOF'
import json
for f in ['results/p5_v21_full_qualification_battery.json','results/p5_v3_final_qualified_holdout.json']:
    d=json.load(open(f)); print(f, {k:d[k] for k in d if 'PASS' in k.upper() or 'verdict' in k.lower() or 'status' in k.lower()})
EOF
git show 97b8589:pre_registration/ 2>/dev/null | head; git log --all --oneline -- results/p5_v21_full_qualification_battery.json</parameter>
</invoke>


<invoke name="Bash">
<parameter name="command">cd "C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207" && git show 5a4696d:pre_registration/PHASE5_V3_PREREGISTRATION_LOCK.json | python -I -c "import json,sys;d=json.load(sys.stdin);print(json.dumps({k:v for k,v in d.items() if any(s in k.lower() for s in ['motiv','rationale','note','scope','thr','select','v2','clause','criteria'])},indent=1)[:6000])"</parameter>
</invoke>


<invoke name="Bash">
<parameter name="command">cd "C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207" && python -I - <<'EOF'
import pandas as pd
t=pd.read_parquet('data/p5_v3_all_trials.parquet')
n=t[t.trial_type=='null']
print(n['dbic_ecc'].describe(percentiles=[.9,.95,.99]))
print((n.dbic_ecc>16).sum(), (n.dbic_ecc>12.52).sum(), len(n))
r=t[t.trial_type=='real_nonnss']; print(r.dbic_ecc.describe(percentiles=[.9,.95,.99]))
print(r.sort_values('dbic_ecc',ascending=False)[['source_id','g_band','dbic_ecc','P_ecc_best']].head(6))
EOF</parameter>
</invoke>


<invoke name="Bash">
<parameter name="command">cd "C:/Users/OFFICE3/.gemini/antigravity/scratch/gaia_dr4_frontiers_20261207" && python -I - <<'EOF'
import json
d=json.load(open('results/p5_v21_full_qualification_battery.json'))
v3=d.get('V3') or d.get('v3_nulls') or d
print(json.dumps({k:v for k,v in d.items() if 'null' in k.lower() or 'v3' in k.lower()},indent=1)[:3000])
EOF</parameter>
</invoke>


I verified the dossier against the repo. Hashes match, the lock is clean, and the numbers reproduce. There is one defect I can't wave through, so Q1 is a qualified NO.

## What I checked

| Check | Result |
|---|---|
| `git diff 5a4696d HEAD` on script 39, the lock JSON and `p3_epoch_engine.py` | Empty. Lock intact, worktree clean. |
| `MANIFEST_P5_V3.sha256` (18 files, including the 8 untracked parquets and the figure) | All OK |
| Engine SHA-256 | Matches `42f12af7…e7e2` |
| Offline replay from `p5_v3_consumed_transits.parquet` (candidate `5941365600765264128`, NSS and random hosts) | Reproduces `dbic_circ`, `dbic_ecc`, `P_ecc_best` and `e_ecc_best` in `p5_v3_all_trials.parquet` |
| V1–V5 figures in the dossier against `results/p5_v3_final_qualified_holdout.json` | Consistent. The 5/5 clause outcome as pre-registered is real. |

## Q1 — `QUALIFIED` promotion: **NO** (for now)

**Blocking defect: the decision threshold was tuned on the previous null distribution, so V3 is not an independent test.**

- In v2.1, the null `q99` was **+12.52** at `thr = 10.0`. The v3 lock then set `thr = 16.0` (k_sys locked at 1.33) after seeing that distribution. The motivation comes from v2.1 failing V2/V3.
- In v3, the null `q99` is **+16.12**, almost exactly at the new threshold. `4/300` nulls exceed 16, and the FPR of 1.33% (upper CI 3.38%) passes with little margin.
- The scope restriction to `G ≥ 8.5` was also chosen because v2.1 failed in the bright stratum.

Re-locking after a failure is legitimate, and the trail is honest. But the v3 battery is the first test of a threshold and scope chosen from v2.1 failures, by the same team on the same engine. The result supports "passes at the operating point chosen after v2.1". It does not yet support an unconditional `QUALIFIED`.

**What would clear it, any one of these:**
1. A further disjoint holdout, the 6th, with `thr = 16.0`, `k_sys = 1.33` and scope frozen with no changes, passing V2 and V3 again. This is the cleanest option and the shard pool `[9:…]` appears available.
2. Recording the status as `QUALIFIED-PROVISIONAL (post-hoc threshold)`, with promotion to `QUALIFIED` conditional on (1).

Two secondary issues are not blocking alone but must go in the ledger:
- **Sampling gap `G 11.00–11.64`:** nothing was tested there. The envelope must either exclude it or state it as untested. Interpolation is not validated.
- **Real-orbit evidence inside the blind-search envelope is thin.** Only 5 NSS orbits have `ruwe_asa < 1.20`, and those are significance > 15 (strong signals). Threshold-level sensitivity for blind searches rests on the V4 injections, not on real orbits.

## Q2 — `v2.1` disposition: **YES**

Record v2.1 as a completed, failed, pre-registered attempt (`ALL_5_CLAUSES_PASS = False`; V2 failed at 10/372 = 2.69%, driven by G<8.5 at 5/72 = 6.94%; V3 failed at 8/300 = 2.67%, q99 = +12.52 at thr = 10.0). The ledger should state that v2.1 motivated v3's threshold and scope. Omitting it would hide exactly the information a reader needs to assess v3.

## Q3 — Mandatory ledger wording

Record these verbatim:

1. **Status:** "`QUALIFIED-PROVISIONAL`: threshold `thr_dbic_ecc = 16.0` and bright-star exclusion were selected after the failed v2.1 battery (null q99 = +12.52); v3 null q99 = +16.12. Full `QUALIFIED` requires an untouched confirmatory holdout at frozen settings."
2. **Envelope:** "Valid only for `gaiadr4.all_source_astrometry` sources with non-NULL `ipd_gof_harmonic_amplitude < 0.15`, `ipd_frac_multi_peak ≤ 2`, `ruwe < 1.20` (blind non-NSS), `8.5 ≤ G ≤ 16.0`, `P ∈ [10, 400]` d, `k_sys = 1.33`, `thr = 16.0`. `G 11.00–11.64` is unsampled and untested. `G < 8.5` is excluded (failed in v2.1)."
3. **V2 semantics:** "V2 is a candidate trigger rate on non-NSS stars, not a verified single-star false-positive rate."
4. **Sensitivity basis:** "Sub-RUWE (<1.20) sensitivity rests on empirical-residual injections (163/167 at SNR_eff ≥ 2.5) plus 5/5 high-significance NSS orbits; real-orbit recall near threshold is not established."
5. **Candidate:** "`5941365600765264128` (P = 360 d, e = 0.25) is an unconfirmed trigger. P ≈ 360 d is near the 1-yr scanning/parallax alias and requires alias vetting before any astrophysical claim."
6. **Provenance:** "Pre-registration timestamps are local git commits without external timestamp authority. Data products are bound by SHA-256 manifest (`MANIFEST_P5_V3.sha256`) and are not in git history."
7. **Lineage:** "v1 FAIL, v2 PROVISIONAL, v2.1 FAIL (V2/V3), v3 5/5 at post-hoc operating point."

Item 5 is my own addition: a 360-day best period on the single trigger warrants an explicit alias check.

I've made no changes to the repo. The replay script lives in `scratch/replay_v3/`, outside the project.
