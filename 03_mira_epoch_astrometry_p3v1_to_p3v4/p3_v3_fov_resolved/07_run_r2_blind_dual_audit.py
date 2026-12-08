"""
07_run_r2_blind_dual_audit.py
Strictly blind parallel post-experiment R2 dual audit of locked Study P3-v3
by BOTH Claude Opus and ChatGPT gpt-6.1-sol.
Both write to conversation scratch/ first so neither can read the other's report,
then results are copied into p3_v3_fov_resolved\.
"""
import os, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor

P3V3 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved"
SCRATCH = r"C:\Users\OFFICE3\.gemini\antigravity\brain\d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3\scratch"
os.makedirs(SCRATCH, exist_ok=True)

CLAUDE_EXE = r"C:\Users\OFFICE3\.local\bin\claude.exe"
CODEX_CMD = r"C:\Users\OFFICE3\AppData\Roaming\npm\codex.cmd"

PROMPT = f"""You are a ruthless, strictly independent Round-2 (R2) post-experiment statistical and astronomical referee auditing a completed, pre-registered, strictly classical Gaia DR4 study (**Study P3-v3**).
Do NOT flatter or rubber-stamp. Try actively to break the positive claim, find implementation flaws, hidden confounders, protocol deviations, or overclaiming. You have read-only access to the study directory `{P3V3}` (limit yourself to at most 4 targeted file inspections if needed — key files: `P3_V3_FOV_RESOLVED_PREREG_LOCK.json`, `p3v3_engine.py`, `05_run_locked_p3v3_analysis.py`, `05_locked_p3v3_results.json`).

### 1. Context & Pre-Unblinding Lock Verification
- Study P3-v3 is a **100% fresh, strictly classical** (ZERO quantum framing) follow-up to Study P3-v2 (`NEGATIVE / INSTRUMENTAL_BARRIER_DIAGNOSED`), incorporating all Round-1 pre-unblinding amendments:
  - Bivariate per-visit covariance `sfov^2 K_vfov + svcom^2 K_vcom` (free rho_FOV in [-1, +1]), successive-gap visit assignment (`gap = 2.0 d`), strict ESA 2-bit FOV decoding `(transit_id >> 15) & 0x03 in {{0, 1}}`.
  - Raw uncentered physical `colour_factor_al` in 8p `X_fix` (QR orthogonal rank check, zero silent ridge fallback), plus physical Gaia DR4 hardware `gates` class indicators + `gate * sin/cos(psi)` (`2.0 mas` prior, `>= 5` transits per class).
  - Exact zero-amplitude nesting (`A2 == 0.0` literally) + explicit `A1 = 0, A2 > 0` boundary face + interior face.
  - Whole-visit 5-fold blocked CV (never splits a visit; zero `-1e6` sentinels).
  - Matched-optimizer `B = 100` `np.linalg.cholesky` bootstrap (`20,000` MC draws).
  - Independent unsaturated mid-IR (`AKARI 9um / IRAS 12um`) angular radii (`140/140` Miras, `Spearman = +0.940` vs 2MASS), bracketed profile-REML hierarchical scaling (`[-8, +8]`), `5,000`-bootstrap `Delta_rho` component specificity, mandatory within-star single-hardware-gate refit, and exact linear-operator `W`-projected visit-averaged cross-check.
- **Sample & Blindness:** `N = 200` fresh unseen Gaia DR4 Golden-Sample stars (`0 / 463` overlap with all prior P3-v1/P3-v2/dev stars; ZERO astrometry columns used in selection).
- **Verified Pre-Unblinding SHA-256 Hashes (verified in both `04_fetch` and `05_run`):**
  - `P3_V3_FOV_RESOLVED_PREREG_LOCK.json`: `61a1816293d3e495ae4c325aed76e74966712191fd9f0bf73c1a541f35e7711c`
  - `p3v3_engine.py`: `dc28df8f0d536844e95a54861614d0f7f947428f2e4e324231193a267e0c3e3d`
- **Execution Integrity:** `200/200` stars fetched with `>= 25` matched transits (`15,833` transits, `0` drops); `200/200` stars `5/5` valid whole-visit CV folds; `0/200` `cf_dropped`; double-run determinism self-test (`3` stars, `B=20`): `max|dREML| = max|dCV| = max|dBoot| = 0.000e+00`, `max|L@L.T - S| = 5.33e-15`.

### 2. Complete Locked Results (`05_locked_p3v3_results.json`)
**Subpool Summary (`B = 100` matched-optimizer Cholesky bootstrap, `20,000` MC draws):**
| Subpool | N | med G | BP-RP | med th_midIR | sfov | svcom | jit | A1_al | med sig2D (mas) | sig2D/thIR | f(A2=0) [boot] | p<=0.05 | emp_Z (p_z) | emp_p_sum_lrt | CV_HL [95% CI] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| FRESH_BRIGHT_CEPH | 45 | 9.20 | 1.94 | 0.16 | 0.000 | 0.000 | 0.007 | 0.006 | 0.0004 | 0.002 | 38% [42%] | 4/45 (8.9%) | +0.63 (0.262) | 1.0e-4 | -0.269 [-0.385, -0.135] |
| FRESH_BRIGHT_SRV  | 15 | 9.75 | 4.73 | 0.53 | 0.077 | 0.000 | 0.052 | 0.026 | 0.0005 | 0.001 | 40% [40%] | 1/15 (6.7%) | -0.49 (0.677) | 0.735  | -0.663 [-1.398, -0.078] |
| FRESH_SMALL_MIRA  | 45 | 9.95 | 4.73 | 0.55 | 0.136 | 0.000 | 0.060 | 0.039 | 0.0000 | 0.000 | 56% [40%] | 2/45 (4.4%) | -1.79 (0.966) | 0.475  | -0.533 [-0.949, -0.044] |
| FRESH_MED_MIRA    | 30 | 8.70 | 5.11 | 0.97 | 0.139 | 0.000 | 0.061 | 0.035 | 0.1457 | 0.156 | 17% [40%] | 6/30 (20%)  | +4.47 (0.00010)| 5.0e-5 | +0.148 [-0.332, +2.076] |
| FRESH_LARGE_MIRA  | 65 | 8.21 | 5.77 | 2.44 | 0.104 | 0.000 | 0.101 | 0.116 | 0.5051 | 0.187 | 11% [40%] | 34/65 (52%) | +12.38 (0.00005)| 5.0e-5 | +3.132 [+1.151, +6.294] |

**Gate G1 (`FRESH_LARGE_MIRA`, `N = 65`) & Sensitivities:**
- `emp_Z = +12.38 (p = 0.00005, MC floor 1/20,001)`, `LOSO max emp_p_z (65 drops) = 0.00005`.
- Whole-visit CV `HL = +3.132 [+1.151, +6.294]` (`Wilcoxon p = 3.21e-4`), `med sig2D / th_midIR = 0.187` (inside `[0.03, 0.25]`).
- Accel-filtered (`p_8p_accel >= 0.01` under `M3_1D_BV`, `N = 60`): `emp_Z = +12.39 (p = 0.00005)`, `CV_HL = +3.417 [+1.365, +6.361]`.
- Period-alias filtered (`|P - 365| >= 40 d`, `N = 41`): `emp_Z = +10.48 (p = 0.00005)`, `CV_HL = +4.148 [+1.392, +10.109]`.
- Visit-gap `{1.0, 4.0} d`: `1.0 d -> emp_Z = +11.74 (p = 0.00005), sig2D = 0.5051`; `4.0 d -> emp_Z = +12.15 (p = 0.00005), sig2D = 0.5051`.
- Exact linear-operator `W`-projected visit-averaged cross-check (`N = 65/65`): `med_w_sig2D = 0.4495 mas` vs primary `0.5051 mas` (`ratio = 0.890`, inside `[0.5, 2.0]`), `med_w_LRT = 1.214`.

**Gate G2 (Controls, Single-Hardware-Gate Refit, Dose-Response):**
- Separate controls BOTH pass null (`CEPH +0.63 / CV -0.269 / p<=.05 8.9%`; `SRV -0.49 / CV -0.663 / p<=.05 6.7%`).
- Mandatory within-star single-hardware-gate refit (`dom_hw_gate_n >= 25`, ZERO gate transitions inside each star): `N_elig = 57/65`, `emp_Z = +6.65 (p = 0.00005)`, `med_sig2D = 0.3534 mas` (`med n_tr 73 -> 55`, `med sig2D 0.476 -> 0.353 mas`).
- Dose-response across `140` Miras: `0.5051 > 0.1457 > 0.0000 mas`, `Spearman = +0.687 (p = 6.86e-21)`, `MW(LARGE > MED) p = 6.21e-7`, `MW(LARGE > SMALL) p = 1.28e-13`.
- Overlapping BP-RP `[4.5, 5.8]` (`N = 85` Miras): `Spearman(th_midIR, sig2D) = +0.635 (p = 6.69e-11)`.

**Gate G3 (`N = 140` Miras, Co-Primary Bracketed Hierarchical Profile-REML + 5,000-Bootstrap Component Specificity):**
- `G3_H1_midIR_prim_140` (non-collinear 6 controls, `VIF=5.54`): `gamma = +1.542 [1.108, 2.086] (bracketed=True, p = 3.00e-12, tau = 0.055 dex)`; excl accel (`N=131`): `+1.540 [1.109, 2.088] (p = 4.54e-12)`.
- `G3_H1_2mass_prim_140` (`VIF=4.34`): `gamma = +0.962 [0.484, 1.512] (bracketed=True, p = 6.76e-5, tau = 0.160 dex)`; excl accel (`N=131`): `+0.976 [0.489, 1.540] (p = 6.68e-5)`.
- `G3_H1_vb99_sens_140`: `gamma = +0.503 [0.211, 0.813] (bracketed=True, p = 9.52e-4)`.
- `G3_H1_midIR_collinear_G_bprp_sens`: `gamma = +2.005 [1.528, 2.561] (p = 1.17e-13)` (note `med_G_ep = +0.213, p = 8.4e-6`, `med_bprp_ep = -0.210, p = 0.040`).
- `G3_H2_secondary_R_vs_plx_140`: `b_R = +3.458 [2.209, 4.871] (p = 3.85e-8)`, `b_d = +0.739 [0.273, 1.249] (p = 1.97e-3)`.
- 5,000-Bootstrap Component Specificity (`rho_sig2d = +0.473, p = 7.69e-9`):
  - vs `jit_sum` (`+0.208, p=0.016`): `Delta_rho = +0.265 [+0.033, +0.500]` (`>0: True`)
  - vs `sfov_sum` (`-0.131, p=0.131`): `Delta_rho = +0.605 [+0.337, +0.849]` (`>0: True`)
  - vs `A1_al` (`+0.030, p=0.728`): `Delta_rho = +0.443 [+0.182, +0.700]` (`>0: True`)
  - vs `svcom_sum` (`-0.004, p=0.967`): `Delta_rho = +0.477 [+0.225, +0.698]` (`>0: True`)
- **Locked Decision Table Output:** `CONFIRMED_2D_SKY_EXCESS` (`G1=True, G2=True, G3=True, plaus=True, sens_agree=True`).

### 3. Potential Weaknesses & Critical Diagnostics Surfaced for Your Scrutiny
1. **`FRESH_BRIGHT_CEPH` `emp_p_sum_lrt = 1.0e-4`:** Driven by 2 high-LRT Cepheids (`5884729035255064064`: `LRT=15.28, CV=+27.3, p_accel=0.0102`; `4096140001386430080`: `LRT=14.36, CV=+48.6, p_accel=0.0000` — classic orbital binary Cepheids), while `emp_Z = +0.63 (p=0.26)`, `CV_HL = -0.269`, `4/45` `p<=.05`.
2. **Physical Hardware Gate Concentration (`dom_hw_gate == 4`) & `frac_hw_gated` Invariance:** Because all Gaia stars with `G < 12` use hardware TDI gates (`hw_gate > 0`), `frac_hw_gated` has median `1.00` in ALL 5 subpools (leaving its covariate CI wide/unbracketed in G3!). Furthermore, `dom_hw_gate == 4` (`G < 8.8`) holds for `63/65` of `LARGE_MIRA`, `21/30` of `MED_MIRA`, `5/45` of `SMALL_MIRA`, `6/45` of `BRIGHT_CEPH`, `0/15` of `BRIGHT_SRV`. Post-unblinding stratification shows: among `dom_hw_gate == 4` stars, `0/6` Cepheids (`med_sig2D = 0.0002, CV = -0.61`), `0/5` Small Miras (`0.0000, CV = -0.97`), `5/21` Med Miras (`0.1577`), `33/63` Large Miras (`0.5051, CV = +1.25`); within `dom_hw_gate == 4` Miras (`N = 89`), `Spearman(thIR, sig2D) = +0.725 (p = 9.2e-16)`; within non-Gate-4 Miras (`N = 51`), `Spearman = +0.384 (p = 5.4e-3)` (`LARGE 0.924 > MED 0.114 > SMALL 0.000`); and inside `Single-HW-Gate` (`N = 57`), `med_sig2D(G >= 8.5) = 0.376` vs `(G < 8.5) = 0.350 mas`. Note `FRESH_BRIGHT_SRV` has `0/15` Gate-4 stars (`14/15` Gate 8, `1/15` Gate 7), so there is NO red `BP-RP > 4.5` compact non-Mira Gate-4 control except the `5` Gate-4 `SMALL_MIRA` (`BP-RP = 4.10, 0/5` sig).
3. **Why is `gamma_midIR = +1.542 [1.108, 2.086]` steeper than `+1.0`, while `gamma_2MASS = +0.962 [0.484, 1.512]` is right at `1.0`? And why is `col_span_95_5` significant (`+0.320, p = 2.9e-4`) in `G3_H1_midIR` (though null `+0.097, p = 0.286` in `G3_H1_2mass`) and `log_sig_al_pred` negative (`-1.28, p = 0.011`)?** Also `is_K_sat_rflg3 == 1` for `65/65` of `LARGE_MIRA`.
4. **Physical Timescale & Non-Convective Alternatives:** Among the `34` `LARGE_MIRA` stars with `p_boot <= 0.05`, median `ell2_sky_d = 282.8 d` (`IQR 155–600 d`, `ell2 / P_puls = 0.705`, note `600 d` upper bound hit by ~25%!). `55/65` have `multipeak == 0` AND `blended == 0` (`med_sig2D = 0.476 mas`). How carefully must we distinguish **confirmed sky-frame 2D astrometric excess scaling with angular radius** from **proof of convective photocentric motion** (vs unresolved binaries, asymmetric circumstellar dust scattering, or residual Gate-4 × extreme-color 2D PSF systematics)?

### Required Structured Audit Output
1. **Protocol & Code Compliance Audit:** Verify lock fidelity, zero post-unblinding goal-post moving, zero data/visit leakage, numerical/statistical rigor (including any subtle implementation issues you spot in `p3v3_engine.py` or `05_run_locked_p3v3_analysis.py`).
2. **Adversarial Confounder & Failure-Mode Critique:** Attack every possible residual confounder (Gate-4 × extreme redness `BP-RP ~ 5.8`, `frac_hw_gated` invariance, `gamma_midIR = 1.54` vs `1.0`, `col_span_95_5`, `ell2 = 600 d` boundary hits, Cepheid `sum_lrt`, binary contamination, circumstellar dust scattering vs photospheric convection).
3. **Final Audited Verdict & DDRA Ledger Disposition:** State clearly one of:
   - `ACCEPT CONFIRMED_2D_SKY_EXCESS (with mandatory caveats)`
   - `DOWNGRADE TO INCONCLUSIVE_OR_CONFOUNDED`
   - `REJECT`
   And specify the exact recommended DDRA ledger classification and claim ceiling (what CAN and CANNOT be claimed).
4. **Requested Post-Audit Verification Checks (0 to 3 targeted, fast checks):** If there are any critical diagnostic checks that should be run on existing cached P3-v3 data BEFORE archiving and committing to DDRA (without altering the locked verdict!), list them precisely.
5. **Mandatory Verbatim Caveats:** Provide 3–5 concise, bulleted verbatim caveats that MUST be printed verbatim in the final report and DDRA ledger.
6. **Quantum Labeling Check:** Confirm strictly classical framing (`0` quantum claims).
"""

def run_claude():
    t0 = time.time()
    out_p = os.path.join(SCRATCH, "r2_p3v3_claude_opus.md")
    cmd = [
        CLAUDE_EXE, "-p", "--no-session-persistence",
        "--tools", "Read,Grep", "--allowedTools", "Read,Grep",
        "--permission-mode", "dontAsk",
        "--model", "opus", "--effort", "medium",
        "--output-format", "text",
    ]
    r = subprocess.run(cmd, input=PROMPT, text=True, encoding="utf-8", capture_output=True, cwd=P3V3, timeout=360)
    txt = r.stdout.strip() if r.returncode == 0 else f"ERROR rc={r.returncode}\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}"
    open(out_p, "w", encoding="utf-8").write(txt)
    print(f"[Claude Opus R2] rc={r.returncode}, {len(txt)} chars in {time.time()-t0:.1f}s -> {out_p}", flush=True)
    return out_p, r.returncode

def run_chatgpt():
    t0 = time.time()
    out_p = os.path.join(SCRATCH, "r2_p3v3_chatgpt_gpt61.md")
    cmd = [
        CODEX_CMD, "exec", "-m", "gpt-6.1-sol",
        "-c", 'model_reasoning_effort="medium"',
        "--sandbox", "read-only", "--skip-git-repo-check",
        "-C", P3V3, "-o", out_p, "-",
    ]
    r = subprocess.run(cmd, input=PROMPT, text=True, encoding="utf-8", capture_output=True, cwd=P3V3, timeout=360)
    if not os.path.exists(out_p) or os.path.getsize(out_p) < 50:
        open(out_p, "w", encoding="utf-8").write(f"ERROR rc={r.returncode}\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}")
    sz = os.path.getsize(out_p)
    print(f"[ChatGPT gpt-6.1-sol R2] rc={r.returncode}, {sz} bytes in {time.time()-t0:.1f}s -> {out_p}", flush=True)
    return out_p, r.returncode

if __name__ == "__main__":
    print("Launching STRICTLY BLIND parallel R2 dual audit (Claude Opus + ChatGPT gpt-6.1-sol)...", flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        f1 = ex.submit(run_claude)
        f2 = ex.submit(run_chatgpt)
        p1, rc1 = f1.result()
        p2, rc2 = f2.result()
    # Only AFTER BOTH finish, copy into P3V3 directory!
    dst1 = os.path.join(P3V3, "r2_audit_claude_opus.md")
    dst2 = os.path.join(P3V3, "r2_audit_chatgpt_gpt61.md")
    shutil.copy2(p1, dst1)
    shutil.copy2(p2, dst2)
    print(f"Copied both blind R2 audits to {dst1} (rc={rc1}) and {dst2} (rc={rc2})!", flush=True)
