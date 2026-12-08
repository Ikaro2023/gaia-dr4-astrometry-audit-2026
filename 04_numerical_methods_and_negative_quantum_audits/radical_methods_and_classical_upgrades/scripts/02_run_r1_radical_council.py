"""
02_run_r1_radical_council.py
Strictly blind parallel R1 consultation with Claude Opus (--effort high, read-only)
and ChatGPT (gpt-6.1-sol, reasoning=medium, read-only) on all 3 radical original methods.
Scratch files written ONLY under side-thread artifact dir f41be9d4... (NEVER touching parent dir!).
"""
import os, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_radical_methods_20261208"
COUNCIL = os.path.join(BASE, "council")
SCRATCH = r"C:\Users\OFFICE3\.gemini\antigravity\brain\f41be9d4-5fce-4906-8e25-40209f8b5459\scratch"
os.makedirs(SCRATCH, exist_ok=True)

DOSSIER = open(os.path.join(COUNCIL, "R1_RADICAL_METHODS_DOSSIER.md"), "r", encoding="utf-8").read()

prompt_claude = (
    "You are an independent, brutally honest theoretical physicist & quantum algorithm/chemistry/statistics expert. "
    "Do NOT read council/ files (strictly blind). Keep tool use minimal (0-2 quick reads max if needed) so you focus "
    "100% on deep mathematical kill-tests of Methods #1, #2, and #3. Answer EVERY question quantitatively and bluntly.\n\n"
    + DOSSIER
)
prompt_codex = (
    "You are an independent, brutally honest theoretical physicist & quantum algorithm/chemistry/statistics expert. "
    "Do NOT read council/ files (strictly blind). Keep shell/file calls minimal (0-2 quick checks max if needed) so you focus "
    "100% on deep mathematical kill-tests of Methods #1, #2, and #3. Answer EVERY question quantitatively and bluntly.\n\n"
    + DOSSIER
)

tmp_claude = os.path.join(SCRATCH, "r1_radical_claude_opus.md")
tmp_codex = os.path.join(SCRATCH, "r1_radical_chatgpt_gpt61.md")

def run_claude():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\.local\bin\claude.exe",
        "-p", "--no-session-persistence",
        "--tools", "Read,Glob,Grep", "--allowedTools", "Read,Glob,Grep",
        "--permission-mode", "dontAsk",
        "--model", "opus", "--effort", "high", "--output-format", "text",
    ]
    proc = subprocess.run(cmd, cwd=BASE, input=prompt_claude, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=420)
    with open(tmp_claude, "w", encoding="utf-8", newline="\n") as f:
        f.write(proc.stdout)
    return ("claude_opus", proc.returncode, len(proc.stdout), round(time.time() - t0, 1))

def run_codex():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\AppData\Roaming\npm\codex.cmd",
        "exec", "-m", "gpt-6.1-sol", "-c", "model_reasoning_effort=medium",
        "--sandbox", "read-only", "--skip-git-repo-check", "-C", BASE, "-o", tmp_codex, "-",
    ]
    proc = subprocess.run(cmd, input=prompt_codex, cwd=BASE, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=420)
    sz = os.path.getsize(tmp_codex) if os.path.exists(tmp_codex) else 0
    return ("chatgpt_gpt61", proc.returncode, sz, round(time.time() - t0, 1))

if __name__ == "__main__":
    print(f"Launching STRICTLY BLIND R1 Radical-Methods Council ({len(DOSSIER)} chars)...", flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(run_claude), ex.submit(run_codex)]
        for fut in futs:
            print("DONE:", fut.result(), flush=True)
    if os.path.exists(tmp_claude) and os.path.getsize(tmp_claude) > 0:
        shutil.copy2(tmp_claude, os.path.join(COUNCIL, "r1_radical_claude_opus.md"))
    if os.path.exists(tmp_codex) and os.path.getsize(tmp_codex) > 0:
        shutil.copy2(tmp_codex, os.path.join(COUNCIL, "r1_radical_chatgpt_gpt61.md"))
    print("Archived BOTH R1 blind radical-method consultations!", flush=True)
