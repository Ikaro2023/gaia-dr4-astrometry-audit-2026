"""
10_run_r2_blind_postpilot_audit.py
Launches STRICTLY BLIND Round-2 Post-Pilot Adversarial Audit with:
  1) Claude Opus (--model opus --effort medium, Read/Glob/Grep)
  2) ChatGPT / OpenAI Codex (gpt-6.1-sol, reasoning=medium, read-only sandbox — can verify JSONs & Lean!)
Zero cross-visibility; outputs copied into council/ only after both terminate cleanly.
"""
import os, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208"
COUNCIL = os.path.join(BASE, "council")
SCRATCH = r"C:\Users\OFFICE3\.gemini\antigravity\brain\d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3\scratch"
os.makedirs(SCRATCH, exist_ok=True)
DOSSIER = open(os.path.join(COUNCIL, "R2_POSTPILOT_AUDIT_DOSSIER.md"), "r", encoding="utf-8").read()

prompt_claude = (
    "You are an independent adversarial read-only referee (Read/Glob/Grep only). "
    "Directly inspect `pre_registration/PILOT_PREREGISTRATION_LOCK.json`, `results/04_p2_xover_quantization_ftqc_ams.json`, "
    "`results/05_classical_gaia_dr4_upgrades.json`, `results/07_live_azure_h2e_8gaia_verified.json`, "
    "`results/08_live_tuna9_5jobs_verified.json`, and `lean/GaiaQuantumCrossoverAndLong.lean` "
    "(do NOT read `council/r2_*`). Be ruthless about any deviation from pre-registration (e.g. 8 vs 16 templates, "
    "42.75 vs 40 eHQCs, M3-M2 vs M3-M1 on P3, post-hoc Tuna-9 Z-drift fit) and provide mandatory verbatim caveats.\n\n"
    + DOSSIER
)

prompt_codex = (
    "You are an independent adversarial referee in a read-only sandbox with shell access. "
    "Directly verify the JSON results in `results/` against `pre_registration/PILOT_PREREGISTRATION_LOCK.json`, "
    "independently verify `lean/GaiaQuantumCrossoverAndLong.lean` via `C:\\Users\\OFFICE3\\.elan\\bin\\lean.exe` "
    "(and check 0 sorry / axioms), independently recompute the H2-1E (165/192) and Tuna-9 raw 9-bit histogram marginals "
    "from the raw bitstrings in `results/07_*` and `results/08_*`, and scrutinize every pre-registration deviation "
    "(8 vs 16 templates, 42.75 vs 40 eHQCs, M3-M2 vs M3-M1 on P3, post-hoc Tuna-9 Z-drift). "
    "Do NOT read `council/r2_*`. Give crisp verdicts and mandatory verbatim caveats.\n\n"
    + DOSSIER
)

tmp_claude = os.path.join(SCRATCH, "r2_audit_claude_opus.md")
tmp_codex = os.path.join(SCRATCH, "r2_audit_chatgpt_gpt61.md")

def run_claude():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\.local\bin\claude.exe",
        "-p", "--no-session-persistence",
        "--tools", "Read,Glob,Grep",
        "--allowedTools", "Read,Glob,Grep",
        "--permission-mode", "dontAsk",
        "--model", "opus", "--effort", "medium", "--output-format", "text",
    ]
    proc = subprocess.run(cmd, cwd=BASE, input=prompt_claude, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=360)
    with open(tmp_claude, "w", encoding="utf-8", newline="\n") as f:
        f.write(proc.stdout)
    return ("claude_opus_r2", proc.returncode, len(proc.stdout), round(time.time() - t0, 1))

def run_codex():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\AppData\Roaming\npm\codex.cmd",
        "exec", "-m", "gpt-6.1-sol", "-c", "model_reasoning_effort=medium",
        "--sandbox", "read-only", "--skip-git-repo-check", "-C", BASE, "-o", tmp_codex, "-",
    ]
    proc = subprocess.run(cmd, input=prompt_codex, cwd=BASE, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=420)
    sz = os.path.getsize(tmp_codex) if os.path.exists(tmp_codex) else 0
    return ("chatgpt_gpt61_r2", proc.returncode, sz, round(time.time() - t0, 1))

if __name__ == "__main__":
    print(f"Launching STRICTLY BLIND R2 Post-Pilot Dual Audit ({len(DOSSIER)} chars)...", flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(run_claude), ex.submit(run_codex)]
        for fut in futs:
            print("DONE:", fut.result(), flush=True)
    shutil.copy2(tmp_claude, os.path.join(COUNCIL, "r2_audit_claude_opus.md"))
    shutil.copy2(tmp_codex, os.path.join(COUNCIL, "r2_audit_chatgpt_gpt61.md"))
    print("Copied BOTH R2 blind audits to council/!", flush=True)
