"""
02_run_r1_blind_consultation.py
Launches STRICTLY BLIND parallel consultation with:
  1) Claude Opus (--model opus --effort high, read-only Read/Glob/Grep)
  2) ChatGPT / OpenAI Codex (gpt-6.1-sol, reasoning=high, read-only sandbox)
Both models can inspect the actual Gaia DR4 and Quantum repos on disk,
have ZERO visibility of each other's responses, and write to isolated scratch files
copied to council/ only after both finish.
"""
import os, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208"
COUNCIL = os.path.join(BASE, "council")
SCRATCH = r"C:\Users\OFFICE3\.gemini\antigravity\brain\d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3\scratch"
os.makedirs(SCRATCH, exist_ok=True)

DOSSIER = open(os.path.join(COUNCIL, "R1_QUANTUM_GAIA_CONSULTATION_DOSSIER.md"), "r", encoding="utf-8").read()

prompt_claude = (
    "You are an independent, brutally honest senior physicist specializing in BOTH quantum computing "
    "(fault-tolerant resource estimation, NISQ noise, quantum algorithms) AND observational astrophysics "
    "(Gaia astrometry, periodograms, Bayesian inference). "
    "You have read-only Read/Glob/Grep access if you want to verify files in "
    "`C:\\Users\\OFFICE3\\.gemini\\antigravity\\scratch\\gaia_dr4_frontiers_20261207` or "
    "`C:\\Users\\OFFICE3\\.gemini\\antigravity\\scratch\\quantum_catalog_unconventional_20261207`. "
    "Answer Q1 through Q5 thoroughly, quantitatively, and with ZERO hype or quantum-washing.\n\n"
    + DOSSIER
)

prompt_codex = (
    "You are an independent, brutally honest senior physicist specializing in BOTH quantum computing "
    "(fault-tolerant resource estimation, Clifford+T/QROM costs, NISQ hardware, Grover/QAE) AND "
    "computational astrophysics (Gaia DR4 astrometry, Keplerian orbit search, Bayesian Monte Carlo). "
    "You have read-only access to inspect `C:\\Users\\OFFICE3\\.gemini\\antigravity\\scratch\\gaia_dr4_frontiers_20261207` "
    "and `C:\\Users\\OFFICE3\\.gemini\\antigravity\\scratch\\quantum_catalog_unconventional_20261207` if helpful. "
    "Answer Q1 through Q5 thoroughly, quantitatively, and with ZERO hype or quantum-washing.\n\n"
    + DOSSIER
)

tmp_claude = os.path.join(SCRATCH, "r1_consult_claude_opus.md")
tmp_codex = os.path.join(SCRATCH, "r1_consult_chatgpt_gpt61.md")

def run_claude():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\.local\bin\claude.exe",
        "-p", "--no-session-persistence",
        "--tools", "Read,Glob,Grep",
        "--allowedTools", "Read,Glob,Grep",
        "--permission-mode", "dontAsk",
        "--model", "opus", "--effort", "high", "--output-format", "text",
    ]
    proc = subprocess.run(cmd, cwd=BASE, input=prompt_claude, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=480)
    with open(tmp_claude, "w", encoding="utf-8", newline="\n") as f:
        f.write(proc.stdout)
    return ("claude_opus", proc.returncode, len(proc.stdout), round(time.time() - t0, 1), proc.stderr[:200])

def run_codex():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\AppData\Roaming\npm\codex.cmd",
        "exec", "-m", "gpt-6.1-sol", "-c", "model_reasoning_effort=high",
        "--sandbox", "read-only", "--skip-git-repo-check", "-C", BASE, "-o", tmp_codex, "-",
    ]
    proc = subprocess.run(cmd, input=prompt_codex, cwd=BASE, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=540)
    sz = os.path.getsize(tmp_codex) if os.path.exists(tmp_codex) else 0
    return ("chatgpt_gpt61", proc.returncode, sz, round(time.time() - t0, 1), proc.stderr[:200])

if __name__ == "__main__":
    print(f"Launching STRICTLY BLIND R1 consultation (dossier={len(DOSSIER)} chars)...", flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(run_claude), ex.submit(run_codex)]
        for fut in futs:
            print("DONE:", fut.result(), flush=True)
    shutil.copy2(tmp_claude, os.path.join(COUNCIL, "r1_consult_claude_opus.md"))
    shutil.copy2(tmp_codex, os.path.join(COUNCIL, "r1_consult_chatgpt_gpt61.md"))
    print("Copied both R1 consultation reports into council/!", flush=True)
