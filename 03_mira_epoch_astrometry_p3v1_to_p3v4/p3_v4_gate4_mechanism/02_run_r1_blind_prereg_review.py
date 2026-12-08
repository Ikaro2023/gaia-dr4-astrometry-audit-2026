"""
02_run_r1_blind_prereg_review.py
Strictly blind parallel Round-1 (R1) pre-unblinding design & code audit of Study P3-v4
by BOTH Claude Opus and ChatGPT gpt-6.1-sol BEFORE freezing P3_V4_PREREG_LOCK.json
and BEFORE touching ANY Gaia DR4 epoch astrometry for the 180 fresh stars!
"""
import os, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor

P3V4 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_mira_p3v4_20261208"
SCRATCH = r"C:\Users\OFFICE3\.gemini\antigravity\brain\d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3\scratch"
os.makedirs(SCRATCH, exist_ok=True)

CLAUDE_EXE = r"C:\Users\OFFICE3\.local\bin\claude.exe"
CODEX_CMD = r"C:\Users\OFFICE3\AppData\Roaming\npm\codex.cmd"

PROMPT = f"""You are a ruthless, strictly independent Round-1 (R1) pre-unblinding referee reviewing **Study P3-v4** (a strictly classical, zero-quantum-framing Gaia DR4 follow-up to Study P3-v3).
NO astrometry has been downloaded or touched for ANY of the 180 fresh target stars. You have read-only access to `{P3V4}` (limit yourself to at most 3 targeted inspections: `p3v4_engine.py`, `05_run_locked_p3v4_analysis.py`, `01_build_p3v4_blind_sample.py`).

### 1. Why Study P3-v4 Exists (Directly Addressing Every P3-v3 R2 Blocker)
Study P3-v3 found a strong model-conditional 2D excess in large O-rich Miras, but blind R2 review split (1 conditional accept, 1 downgrade) due to two unresolved scientific & implementation blockers:
1. **Scientific blocker (Gate-4 x Extreme-Redness PSF vs Physical Mechanism):** 63/65 large Miras were dominated by hardware Gate 4 (`G < 8.8`, `BP-RP ~ 5.8`), where NO matched ultra-red Gate-4 non-Mira control existed. Furthermore, the entire Milky Way contains zero hot/compact non-variable stars in `G in [5.5, 8.7] & BP-RP >= 4.5` (`670/673` stars are LPVs!). However, Gaia DR4 `EpochAstrometryGoldenSample` DOES contain **352 fresh unseen low-amplitude (`amp_g = 0.04–0.24 mag`, SIMBAD non-Mira) O-rich giants** in `G = 5.5–8.7` (`100% Gate 4`) and `BP-RP = 4.5–5.7` spanning a `2.1x` angular-radius range (`1.15` vs `2.37 mas`)!
2. **Implementation blockers from P3-v3 R2:** Every single one is fixed BEFORE locking:
   - Both `p3v4_engine.py` AND `05_run_locked_p3v4_analysis.py` AND both frozen blind data parquets (`01_p3v4_blind_metadata.parquet`, `01_p3v4_blind_epoch_photometry_raw.parquet`) will be SHA-256 hashed inside `P3_V4_PREREG_LOCK.json` and asserted at runtime.
   - Clean classical directory name (`gaia_dr4_mira_p3v4_20261208`), `quantum_claims = 0`.
   - Exact lock-literal overlap subset tests coded 1-to-1 inside `05_run_locked_p3v4_analysis.py` BEFORE unblinding.
   - Rank-aware SVD (`rcond = 1e-10`) in ALL partial Spearman and 5,000-bootstrap `Delta_rho` loops (zero unpivoted QR).
   - Pure single-hardware-gate refit (`allow_phot_fallback=False`, asserted `X_gt.shape[1] == 0`, `B = 100` matching primary).
   - True correlation-scaled condition-number guard (`cond <= 1e12`) + explicit covariance jitter counter (`_JITTER_EVENTS`).
   - Upgraded 62-pt profile (`maxiter = 100`, explicit pure-2D `A1 == 0` face at every grid point) AND upgraded `exact_W_operator` (explicit `A1 == 0` face).
   - Working hierarchical profile-likelihood integration (`300`-pt grid, `tau_min = 0.005`, non-degenerate `frac_gate4` replacing `frac_hw_gated`, explicitly labeled working profile-likelihood rather than exact joint REML).
   - Official Gaia DR4 NSS/VIM/Resolved-Pair exclusion, `ell2 < 570 d`, `p_8p_accel >= 0.05`, and `med_G >= 6.0` sensitivity all baked into the locked runner.

### 2. Blind 2x2 Factorial Sample (`N = 180` Fresh Unseen Stars, `0 / 663` Overlap, ZERO Astrometry)
| Fresh Arm (`N = 180`) | N | Med G | f(G<8.8) | Med BP-RP | col_span | G_span | Med th_midIR (mas) | Med amp_g | BP-RP >= 5.0 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `G4_QUIET_RED_SMALL` | 50 | 8.33 | 1.000 | 4.95 | 0.354 | 0.494 | 1.155 | 0.138 | 18 |
| `G4_QUIET_RED_LARGE` | 50 | 6.75 | 1.000 | 4.89 | 0.420 | 0.473 | 2.366 | 0.153 | 13 |
| `G4_FRESH_LARGE_MIRA` | 50 | 7.67 | 0.955 | 5.31 | 2.035 | 2.435 | 1.971 | 1.192 | 33 |
| `G4_FRESH_SMALL_MIRA` | 30 | 10.60 | 0.000 | 5.27 | 2.246 | 2.290 | 0.525 | 1.052 | 22 |

Pre-verified blind overlap counts (zero astrometry):
- `G in [7.0, 8.7] & BP-RP >= 4.80`: `QUIET_LARGE N=14`, `QUIET_SMALL N=50`, `LARGE_MIRA N=23`.
- `th_midIR >= 1.70 & BP-RP >= 4.80 & G <= 8.7`: `LARGE_MIRA N=23` vs `QUIET_LARGE N=33`.

### 3. Locked 5-Outcome Decision Table (`05_run_locked_p3v4_analysis.py`)
1. `INSTRUMENTAL_GATE4_RED_PSF_DETECTED`: `G4_QUIET_RED_SMALL` has `emp_p_z < 0.01`, `CV HL CI_lo > 0`, `med_sig2D >= 0.25 mas`, AND neither `QUIET_LARGE` nor `LARGE_MIRA` exceeds it (`MW p >= 0.05` in overlap `G [7.0, 8.7] & BP-RP >= 4.8 & dom_hw_gate == 4`).
2. `CONFIRMED_TWO_COMPONENT_AGB_EXCESS`: `T1` (Large Mira replication + LOSO + accel>=0.05 + ell2<570 + NSS-clean + pure 1-Gate + non-1yr + W-op) PASS, `T2` (Small Mira null) PASS, `T3_QUIET_SMALL_OK` (`med < 0.20` & [`p >= 0.01` or `CV <= 0`]) PASS, `T4a` (Quiet Giant radius scaling: `QUIET_LARGE` detected + `MW > QUIET_SMALL` in overlap `p < 0.05` + SVD partial rho `p < 0.005`) PASS, `T4b` (Mira > Quiet at matched `th >= 1.70 & BP-RP >= 4.80 & Gate 4` on BOTH `sig2D` and `sig2D/th` `p < 0.01` AND `> QUIET_SMALL` in overlap `p < 0.005`) PASS, AND `T5` Mira working hier + SVD component specificity PASS.
3. `CONFIRMED_MIRA_SPECIFIC_2D_EXCESS`: Same as #2 except `T4a` is False (`QUIET_LARGE` does not show independent radius-scaled excess) while `T4b` is True!
4. `CONFIRMED_RADIUS_ONLY_AGB_EXCESS`: Same as #2 except `T4b` is False (Miras do not exceed Quiet Giants at matched radius/color/Gate-4) while `T4a` and `T5_QUIET_OK` are True!
5. `INCONCLUSIVE_OR_CONFOUNDED`: Otherwise.

### Required Concise Pre-Unblinding R1 Audit Output
1. **Code & Lock Parity Audit:** Inspect `p3v4_engine.py` and `05_run_locked_p3v4_analysis.py` for ANY remaining bug, edge case, rank defect, gate/decision-table mismatch, or leakage BEFORE locking!
2. **Design & Confounder Gaps:** Identify any blind spots in the 2x2 factorial (`G4_QUIET_RED_SMALL` has `thIR = 1.15 mas`, `G4_QUIET_RED_LARGE` has `med G = 6.75` vs `8.33`, `G4_FRESH_LARGE_MIRA` has `min G = 4.52`, `frac_gate4` in `mira_80` vs `quiet_100`, etc.) and specify **exact, minimal amendments** to fold in BEFORE locking (<= 4 crisp actionable items).
3. **Verdict Before Locking:** `APPROVE AS-IS`, `MINOR REVISION (apply exact items, then lock & unblind)`, or `MAJOR REVISION`.
"""

def run_claude():
    t0 = time.time()
    out_p = os.path.join(SCRATCH, "r1_p3v4_claude_opus.md")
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
    print(f"[Claude Opus R1] rc={r.returncode}, {len(txt)} chars in {time.time()-t0:.1f}s -> {out_p}", flush=True)
    return out_p, r.returncode

def run_chatgpt():
    t0 = time.time()
    out_p = os.path.join(SCRATCH, "r1_p3v4_chatgpt_gpt61.md")
    cmd = [
        CODEX_CMD, "exec", "-m", "gpt-6.1-sol",
        "-c", 'model_reasoning_effort="medium"',
        "--sandbox", "read-only", "--skip-git-repo-check",
        "-C", P3V4, "-o", out_p, "-",
    ]
    r = subprocess.run(cmd, input=PROMPT, text=True, encoding="utf-8", capture_output=True, cwd=P3V4, timeout=360)
    if not os.path.exists(out_p) or os.path.getsize(out_p) < 50:
        open(out_p, "w", encoding="utf-8").write(f"ERROR rc={r.returncode}\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}")
    print(f"[ChatGPT gpt-6.1-sol R1] rc={r.returncode}, {os.path.getsize(out_p)} bytes in {time.time()-t0:.1f}s -> {out_p}", flush=True)
    return out_p, r.returncode

if __name__ == "__main__":
    print("Launching STRICTLY BLIND parallel R1 pre-unblinding dual review of Study P3-v4...", flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        f1 = ex.submit(run_claude)
        f2 = ex.submit(run_chatgpt)
        p1, rc1 = f1.result()
        p2, rc2 = f2.result()
    shutil.copy2(p1, os.path.join(P3V4, "r1_prereg_claude_opus.md"))
    shutil.copy2(p2, os.path.join(P3V4, "r1_prereg_chatgpt_gpt61.md"))
    print(f"Copied both blind R1 reviews into {P3V4} (rc1={rc1}, rc2={rc2})!", flush=True)
