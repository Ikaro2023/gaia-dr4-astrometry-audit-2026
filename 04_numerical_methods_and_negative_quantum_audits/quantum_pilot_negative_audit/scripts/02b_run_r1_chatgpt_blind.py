"""
02b_run_r1_chatgpt_blind.py
Runs STRICTLY BLIND ChatGPT (gpt-6.1-sol) consultation with focused read-only scope
(only inspect p3_epoch_engine.py if needed, max 3 quick file reads so it finishes cleanly within 3-5 min).
Zero visibility of Claude Opus's response (stored elsewhere, never referenced).
"""
import os, shutil, subprocess, time

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208"
COUNCIL = os.path.join(BASE, "council")
SCRATCH = r"C:\Users\OFFICE3\.gemini\antigravity\brain\d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3\scratch"
os.makedirs(SCRATCH, exist_ok=True)

DOSSIER = open(os.path.join(COUNCIL, "R1_QUANTUM_GAIA_CONSULTATION_DOSSIER.md"), "r", encoding="utf-8").read()

prompt_codex = (
    "You are an independent, brutally honest senior physicist specializing in BOTH quantum computing "
    "(fault-tolerant resource estimation, Clifford+T/QROM costs, NISQ hardware, Grover/QAE) AND "
    "computational astrophysics (Gaia DR4 astrometry, Keplerian orbit search, Bayesian Monte Carlo). "
    "To keep turnaround crisp, do at most 2 quick read-only checks (e.g. `gaia_dr4_frontiers_20261207/scripts/p3_epoch_engine.py`) "
    "and do NOT browse `council/` (this is a strictly blind consultation). "
    "Answer Q1 through Q5 thoroughly, quantitatively, and with ZERO hype or quantum-washing.\n\n"
    + DOSSIER
)

tmp_codex = os.path.join(SCRATCH, "r1_consult_chatgpt_gpt61.md")
t0 = time.time()
cmd = [
    r"C:\Users\OFFICE3\AppData\Roaming\npm\codex.cmd",
    "exec", "-m", "gpt-6.1-sol", "-c", "model_reasoning_effort=medium",
    "--sandbox", "read-only", "--skip-git-repo-check", "-C", BASE, "-o", tmp_codex, "-",
]
proc = subprocess.run(cmd, input=prompt_codex, cwd=BASE, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=420)
sz = os.path.getsize(tmp_codex) if os.path.exists(tmp_codex) else 0
print("DONE chatgpt_gpt61:", proc.returncode, sz, round(time.time() - t0, 1), proc.stderr[:300], flush=True)
if sz > 0:
    shutil.copy2(tmp_codex, os.path.join(COUNCIL, "r1_consult_chatgpt_gpt61.md"))
    print("Copied ChatGPT R1 consultation to council/!", flush=True)
