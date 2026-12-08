"""
07_run_r2_blind_dual_audit.py
Strictly blind parallel post-experiment R2 dual audit of locked Study P3-v4
by BOTH Claude Opus and ChatGPT gpt-6.1-sol.
Writes to scratch/ first so neither referee can see the other's report.
"""
import os, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor

P3V4 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_mira_p3v4_20261208"
SCRATCH = r"C:\Users\OFFICE3\.gemini\antigravity\brain\d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3\scratch"
os.makedirs(SCRATCH, exist_ok=True)

CLAUDE_EXE = r"C:\Users\OFFICE3\.local\bin\claude.exe"
CODEX_CMD = r"C:\Users\OFFICE3\AppData\Roaming\npm\codex.cmd"

PROMPT = f"""You are a ruthless, strictly independent Round-2 (R2) post-experiment referee auditing completed, pre-registered, strictly classical Gaia DR4 **Study P3-v4** (clean directory `{P3V4}`; ZERO quantum framing).
You have read-only access to `{P3V4}` (limit yourself to at most 4 targeted inspections: `P3_V4_PREREG_LOCK.json`, `P3_V4_LOCK_SHA256.txt`, `05_locked_p3v4_results.json`, `05_run_locked_p3v4_analysis.py`).

### 1. Cryptographic Integrity & R1 Amendment Verification
- **Sample:** `180` fresh unseen Gaia DR4 Golden-Sample stars (`0 / 663` prior overlap; `179/180` retained with `>= 25` transits, `1` dropped; `15,067` matched transits including `10,601` in hardware `Gate 4`; `179/179` stars `5/5` valid whole-visit CV folds; `0` `cf_dropped`; `0` covariance jitter events!).
- **Independent Lock SHA-256 (`P3_V4_LOCK_SHA256.txt`):** `8fa407fb9e4d1562986df2e89d17c923146fa47075e167dae60f1c4a683a5d42`
- **All 5 Pre-Unblinding Hashes Verified at Runtime:**
  - `p3v4_engine.py`: `49ae6359e4b6a48aad99b70bce54a28cb31f7b40e0bd5a5b867ffaded9bd8559`
  - `04_fetch_p3v4_epoch_astrometry.py`: `34b9495ed14d082d3c2372f50ef62b6a5b54dda6cb6f4423b631bdd341a8c283`
  - `05_run_locked_p3v4_analysis.py`: `c3bd6a932644083ce9f7485882af6c7b5d2d369f21a4b7bc635ff6a96bf51ba0`
  - `01_p3v4_blind_metadata.parquet`: `a8618f98eaaa6a00a4a74ce9c8ddc7559854e1046d3475819ff4dbb755067169`
  - `01_p3v4_blind_epoch_photometry_raw.parquet`: `e32e440975617a382588eb93cab720f82b14c9dacbf3e23cd28ac9bd94129556`
- **Post-Unblinding Manifest (`04_unblinded_data_manifest.sha256`) & Complete 4-Table Official NSS/VIM/Pair Coverage Verified:** `12/180` stars flagged (`nss_two_body_orbit: 3`, `nss_multiplicity: 7`, `nss_vim_fl: 2`, `nss_resolved_pair: 2`).
- **Double-Run Determinism Self-Test:** `max|dREML| = max|dCV| = max|dBoot| = 0.000e+00`, `max|L@L.T-S| = 1.07e-14`.
- **Numerical Hygiene Surfacing:** `total_jitter_events = 0`, `prof_reconciled_count = 5`, **`residual_prof_gt_ll_count = 5` (`max = 0.9617`, all 5 in Quiet arms)**, **`tau_dex = 0.0050 (tau_hit_floor = True)`** on all 4 working hierarchical profile fits (centered 201-pt quadrature `quad_diff_vs_401 <= 5e-6`, `opt_success = True`, `cond = 4.3–11.3`), **`0/5,000` SVD bootstrap rank loss**.

### 2. Complete Locked Results (`05_locked_p3v4_results.json`) — LOCKED VERDICT: `INCONCLUSIVE_OR_CONFOUNDED`
**4-Arm Summary (`B = 100` matched-optimizer Cholesky bootstrap, `20,000` MC draws):**
| Fresh Arm | N (G4, NSS) | Med G | BP-RP | th_midIR | Med sig2D (mas) | sig2D/thIR | p<=0.05 | emp_Z (p_z) | Whole-Visit CV HL [95% CI] | Pure 1-Gate (B=100, X_gt=0) | W-Op Ratio (same stars) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---:|
| `G4_QUIET_RED_SMALL` | 50 (49, 3) | 8.33 | 4.95 | 1.16 | **0.0853** | 0.075 | 2/50 (4%) | +1.58 (0.060) | **-0.426** [-0.823, -0.002] | Z=+1.0 (0.065) | 0.387 |
| `G4_QUIET_RED_LARGE` | 50 (50, 2) | 6.75 | 4.89 | 2.37 | **0.1429** | 0.052 | 6/50 (12%) | +2.85 (0.0033) | **+0.024** [-0.482, +1.290] | Z=+2.7 (0.146) | 1.287 |
| `G4_FRESH_SMALL_MIRA` | 30 (1, 4) | 10.60 | 5.27 | 0.53 | **0.0696** | 0.150 | 2/30 (7%) | +1.66 (0.052) | **-0.532** [-0.973, -0.104] | n/a | n/a |
| `G4_FRESH_LARGE_MIRA` | 49 (49, 3) | 7.66 | 5.29 | 1.93 | **0.3207** | 0.135 | 11/49 (22%) | **+6.29 (5.0e-5)** | **-0.096** [-0.763, +0.799] | **Z=+4.1 (0.225)** | **0.981** |

**Why Each Locked Gate Passed or Failed (`ARMS_ELIGIBLE = True`):**
- **`T1_MIRA_REPLICATION = False`:** `emp_Z = +6.29 (p=5e-5)`, `LOSO max p = 5e-5`, pure 1-Gate `Z = +4.06 (p=5e-5, med=0.225)`, `W ratio = 0.981`, AND ALL 6 sensitivity slices (`min_G >= 6.0 N=36 Z=+5.19`, `med_G >= 6.0 N=45 Z=+5.51`, `accel >= 0.05 N=37 Z=+5.23`, `ell2 < 570 N=38 Z=+4.53`, `NSS-clean N=46 Z=+6.12`, `|P-365| >= 40 N=25 Z=+3.64 p=4e-4`) passed `emp_p`! **ONLY whole-visit `CV_HL = -0.096 [-0.763, +0.799]` failed `> 0`.**
- **`T2_SMALL_MIRA_NULL = True`**, **`T3_PSF_TRIGGER = False`**, **`T3_QUIET_SMALL_OK = True`**.
- **`T4a_QUIET_RADIUS_SCALING = False`:** `QUIET_LARGE` had `emp_Z = +2.85 (p=0.0033)`, `med=0.143 mas`, `CV_HL = +0.024 [-0.48, +1.29]`, overlap `MW(QL > QS) p = 0.183`, `SVD partial rho(Quiet-100) = +0.140 [-0.045, +0.312] (p = 0.174)`.
- **`T4b_MIRA_GT_QUIET_MATCHED = False` (narrow misses on 2 of 5 sub-criteria!):**
  - `MW(ML > QS)` overlap `G[7,8.7], BP>=4.8, G4` (`N=22 vs 49`): **`0.387 vs 0.087 mas, p = 1.39e-4` (PASS)**
  - `MW(ML > QL)` matched `th>=1.7, BP>=4.8, G[6,8.7], G4` (`N=20 vs 29`): **`sig2D: 0.523 vs 0.125 mas, p = 0.00825 < 0.01` (PASS)**; **`sig2D/th: 0.167 vs 0.052, p = 0.01147` (missed `< 0.01` by `0.0015`!)**
  - `MW(ML > QL)` dust-matched `r25_12 in [0.405, 0.592]` (`N=12 vs 18`): **`0.425 vs 0.123 mas, p = 0.0194 < 0.05` (PASS)**
  - `MW(ML > QL)` AKARI-only (`N=18 vs 27`): **`0.425 vs 0.125 mas, p = 0.0311`**
  - Common-support Gate-4 (`N=119`) SVD partial `rho(is_mira | th, G, BP, ntr) = +0.221 [+0.001, +0.424] (p = 0.0176)` (missed `< 0.01` by `0.0076`!); `rho(th | is_mira, G, BP, ntr) = +0.310 [+0.134, +0.471] (p = 7.43e-4)`!
  - **Within-Large-Mira amplitude confound (`N=49`):** `SVD partial rho(col_span | th, G, ntr) = -0.0023 [-0.287, +0.286] (p = 0.988)` (`AMP_CONFOUNDED = False`!).
- **`T5_MIRA_OK = False`:** Working hierarchical `mira_80` `gamma = +1.394 [+0.619, +1.779] (p=2.27e-6)` AND `large_mira_50_only` `gamma = +1.392 [+0.608, +1.806] (p=3.59e-6)` AND `mira_akari_dust_adj` `gamma = +1.653 (p=0.016, r25_12 p=0.692)` all passed; `Delta_rho` passed vs `sfov` (`+0.456 [+0.056, +0.806]`) and `svcom` (`+0.513 [+0.215, +0.760]`), **failed vs `jit` (`+0.263 [-0.099, +0.596]`) and `A1` (`+0.278 [-0.092, +0.576]`)**.

### 3. Strictly Post-Unblinding Exploratory Diagnostic (NOT Altering Locked Verdict!)
Because P3-v3 had already used the 65 largest Miras (`theta_R >= 2.0 mas`), P3-v4's `G4_FRESH_LARGE_MIRA` (`N=49`) had `25/49` stars at `theta_R in [1.45, 2.0) mas` and `24/49` at `theta_R >= 2.0 mas`:
- `theta_R < 2.0 mas` (`N=25`, med `1.62 mas`): `med sig2D = 0.155 mas`, `1/25 p<=.05`, `emp_Z = +1.79 (p=0.042)`, `CV_HL = -0.987 [-1.72, -0.43]`.
- `theta_R >= 2.0 mas` (`N=24`, med `2.86 mas`): `med sig2D = 0.597 mas (0.191 * thIR)`, `10/24 p<=.05`, `emp_Z = +7.19 (p=5e-5)`, `CV_HL = +1.750 [+0.052, +5.270]`.
- Contrast with `G4_QUIET_RED_LARGE` at `theta_R >= 2.5 mas` (`N=22`, med `G = 6.20`, med `thIR = 3.43 mas`, `100% Gate 4`): `med sig2D = 0.148 mas (0.040 * thIR)`, `2/22 p<=.05`, `emp_Z = +1.29 (p=0.099)`, `CV_HL = -0.507 [-1.44, +0.38]`.

### Required Concise R2 Audit Output
1. **Protocol, Integrity & R1-Fix Compliance Audit:** Confirm whether ALL R1 amendments were cleanly implemented and whether the locked `INCONCLUSIVE_OR_CONFOUNDED` verdict is faithfully honored (flag any remaining numerical issues like `tau=0.005` floor or 5 residual `prof > ll` stars).
2. **Scientific Synthesis Across P3-v3 + P3-v4:** State brutally honestly what P3-v4 **ACTUALLY RESOLVED** (specifically regarding the Gate-4 × extreme-redness uniform PSF hypothesis, `col_span` linearity, official NSS/VIM exclusion, and Mira vs Quiet Gate-4 giant contrast) versus what **STILL REMAINS UNRESOLVED** (physical mechanism: pulsation-amplified convection vs asymmetric dust scattering vs uncatalogued companions vs high-amplitude `G_span` bright-star calibration).
3. **Final Audited Verdict & DDRA Ledger Disposition:** Confirm `ACCEPT LOCKED VERDICT: INCONCLUSIVE_OR_CONFOUNDED` and state the exact recommended DDRA ledger classification & claim ceiling.
4. **Mandatory Verbatim Caveats (3–5 crisp bullets)** + **Quantum Labeling Check (`0` quantum claims)**.
"""

def run_claude():
    t0 = time.time()
    out_p = os.path.join(SCRATCH, "r2_p3v4_claude_opus.md")
    cmd = [
        CLAUDE_EXE, "-p", "--no-session-persistence",
        "--tools", "Read,Grep", "--allowedTools", "Read,Grep",
        "--permission-mode", "dontAsk",
        "--model", "opus", "--effort", "medium",
        "--output-format", "text",
    ]
    r = subprocess.run(cmd, input=PROMPT, text=True, encoding="utf-8", capture_output=True, cwd=P3V4, timeout=360)
    txt = r.stdout.strip() if r.returncode == 0 else f"ERROR rc={r.returncode}\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}"
    open(out_p, "w", encoding="utf-8").write(txt)
    print(f"[Claude Opus R2] rc={r.returncode}, {len(txt)} chars in {time.time()-t0:.1f}s -> {out_p}", flush=True)
    return out_p, r.returncode

def run_chatgpt():
    t0 = time.time()
    out_p = os.path.join(SCRATCH, "r2_p3v4_chatgpt_gpt61.md")
    cmd = [
        CODEX_CMD, "exec", "-m", "gpt-6.1-sol",
        "-c", 'model_reasoning_effort="medium"',
        "--sandbox", "read-only", "--skip-git-repo-check",
        "-C", P3V4, "-o", out_p, "-",
    ]
    r = subprocess.run(cmd, input=PROMPT, text=True, encoding="utf-8", capture_output=True, cwd=P3V4, timeout=360)
    if not os.path.exists(out_p) or os.path.getsize(out_p) < 50:
        open(out_p, "w", encoding="utf-8").write(f"ERROR rc={r.returncode}\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}")
    print(f"[ChatGPT gpt-6.1-sol R2] rc={r.returncode}, {os.path.getsize(out_p)} bytes in {time.time()-t0:.1f}s -> {out_p}", flush=True)
    return out_p, r.returncode

if __name__ == "__main__":
    print("Launching STRICTLY BLIND parallel R2 dual audit of Study P3-v4...", flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        f1 = ex.submit(run_claude)
        f2 = ex.submit(run_chatgpt)
        p1, rc1 = f1.result()
        p2, rc2 = f2.result()
    shutil.copy2(p1, os.path.join(P3V4, "r2_audit_claude_opus.md"))
    shutil.copy2(p2, os.path.join(P3V4, "r2_audit_chatgpt_gpt61.md"))
    print(f"Copied both blind R2 audits into {P3V4} (rc1={rc1}, rc2={rc2})!", flush=True)
