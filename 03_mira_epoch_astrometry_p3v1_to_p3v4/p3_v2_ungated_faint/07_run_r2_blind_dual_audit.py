"""
07_run_r2_blind_dual_audit.py
Runs strictly blind parallel post-experiment R2 audit by:
  - Claude Opus (effort=medium, Read+Grep only, max 4 targeted checks)
  - ChatGPT gpt-6.1-sol (reasoning=medium, sandbox read-only)
Writes outputs to conversation scratch/ first so neither referee can ever see the other's file,
then copies both into p3_ungated_faint/r2_audit_*.md after completion.
"""
import os, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor

OUT = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_ungated_faint"
SCRATCH = r"C:\Users\OFFICE3\.gemini\antigravity\brain\d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3\scratch"
PROMPT_PATH = os.path.join(SCRATCH, "p3v2_blind_r2_prompt.txt")
prompt_text = open(PROMPT_PATH, "r", encoding="utf-8").read()

tmp_claude = os.path.join(SCRATCH, "p3v2_r2_audit_claude_opus.md")
tmp_codex = os.path.join(SCRATCH, "p3v2_r2_audit_chatgpt_gpt61.md")

def run_claude():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\.local\bin\claude.exe",
        "-p", "--no-session-persistence",
        "--tools", "Read,Grep",
        "--allowedTools", "Read,Grep",
        "--permission-mode", "dontAsk",
        "--model", "opus", "--effort", "medium", "--output-format", "text",
    ]
    proc = subprocess.run(cmd, cwd=OUT, input=prompt_text, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=360)
    open(tmp_claude, "w", encoding="utf-8", newline="\n").write(proc.stdout)
    return ("claude_opus", proc.returncode, len(proc.stdout), round(time.time() - t0, 1), proc.stderr[:200])

def run_codex():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\AppData\Roaming\npm\codex.cmd",
        "exec", "-m", "gpt-6.1-sol", "-c", "model_reasoning_effort=medium",
        "--sandbox", "read-only", "--skip-git-repo-check", "-C", OUT, "-o", tmp_codex, "-",
    ]
    proc = subprocess.run(cmd, input=prompt_text, cwd=OUT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=360)
    sz = os.path.getsize(tmp_codex) if os.path.exists(tmp_codex) else 0
    return ("chatgpt_gpt61", proc.returncode, sz, round(time.time() - t0, 1), proc.stderr[:200])

print("Launching STRICTLY BLIND P3-v2 dual R2 audit (Claude Opus + ChatGPT gpt-6.1-sol)...", flush=True)
with ThreadPoolExecutor(max_workers=2) as ex:
    f1, f2 = ex.submit(run_claude), ex.submit(run_codex)
    for res in (f1.result(), f2.result()):
        print("DONE:", res, flush=True)

if os.path.exists(tmp_claude) and os.path.getsize(tmp_claude) > 200:
    shutil.copy2(tmp_claude, os.path.join(OUT, "r2_audit_claude_opus.md"))
if os.path.exists(tmp_codex) and os.path.getsize(tmp_codex) > 200:
    shutil.copy2(tmp_codex, os.path.join(OUT, "r2_audit_chatgpt_gpt61.md"))
print("Saved both strictly blind R2 audit reports!", flush=True)
