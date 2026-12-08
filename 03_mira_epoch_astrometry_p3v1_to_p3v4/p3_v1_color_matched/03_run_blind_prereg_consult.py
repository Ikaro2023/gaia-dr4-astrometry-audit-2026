"""
03_run_blind_prereg_consult.py
Runs STRICTLY BLIND pre-unblinding design review with Claude Opus and ChatGPT (gpt-6.1-sol)
in parallel BEFORE a single Gaia DR4 astrometric measurement is fetched!
"""
import os, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208"
P3DIR = os.path.join(BASE, "p3_color_matched")
SCRATCH = r"C:\Users\OFFICE3\.gemini\antigravity\brain\d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3\scratch"
os.makedirs(SCRATCH, exist_ok=True)

DOSSIER = open(os.path.join(P3DIR, "03_prereg_design_dossier.md"), "r", encoding="utf-8").read()

SYS_PROMPT = (
    "You are an independent, brutally honest senior astrophysicist & statistician specializing in "
    "Gaia epoch astrometry, AGB/Mira convective photocenter variability, Gaussian processes, and "
    "pre-registered causal inference. This is a STRICTLY BLIND pre-unblinding protocol review "
    "(no astrometric data have been fetched yet). Do NOT browse any council/ or scratch/ directories. "
    "Answer Questions 1–4 concisely, sharply, and concretely with exact mathematical/statistical "
    "recommendations to harden the pre-registration lock.\n\n" + DOSSIER
)

tmp_claude = os.path.join(SCRATCH, "p3_r1_prereg_claude_opus.md")
tmp_codex = os.path.join(SCRATCH, "p3_r1_prereg_chatgpt_gpt61.md")

def run_claude():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\.local\bin\claude.exe",
        "-p", "--no-session-persistence",
        "--tools", "",
        "--permission-mode", "dontAsk",
        "--model", "opus", "--effort", "high", "--output-format", "text",
    ]
    proc = subprocess.run(cmd, cwd=P3DIR, input=SYS_PROMPT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    with open(tmp_claude, "w", encoding="utf-8", newline="\n") as f:
        f.write(proc.stdout)
    return ("claude_opus", proc.returncode, len(proc.stdout), round(time.time() - t0, 1), proc.stderr[:200])

def run_codex():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\AppData\Roaming\npm\codex.cmd",
        "exec", "-m", "gpt-6.1-sol", "-c", "model_reasoning_effort=medium",
        "--sandbox", "read-only", "--skip-git-repo-check", "-C", P3DIR, "-o", tmp_codex, "-",
    ]
    proc = subprocess.run(cmd, input=SYS_PROMPT, cwd=P3DIR, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    sz = os.path.getsize(tmp_codex) if os.path.exists(tmp_codex) else 0
    return ("chatgpt_gpt61", proc.returncode, sz, round(time.time() - t0, 1), proc.stderr[:200])

if __name__ == "__main__":
    print(f"Launching blind pre-unblinding review (dossier={len(DOSSIER)} chars)...", flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        for res in [f.result() for f in [ex.submit(run_claude), ex.submit(run_codex)]]:
            print("DONE:", res, flush=True)
    shutil.copy2(tmp_claude, os.path.join(P3DIR, "r1_prereg_claude_opus.md"))
    shutil.copy2(tmp_codex, os.path.join(P3DIR, "r1_prereg_chatgpt_gpt61.md"))
    print("Saved both blind pre-registration reviews!", flush=True)
