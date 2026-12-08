"""
03b_run_r1_blind_prereg_review.py
Runs strictly blind parallel R1 pre-unblinding review by:
  - Claude Opus (effort=medium, Read+Grep only)
  - ChatGPT gpt-6.1-sol (reasoning=medium, sandbox read-only)
Writes temporary outputs to scratch/ first so neither referee sees the other's review,
then copies both into p3_v3_fov_resolved/r1_prereg_*.md after completion.
"""
import os, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor

P3V3 = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_quantum_pilot_20261208\p3_v3_fov_resolved"
SCRATCH = r"C:\Users\OFFICE3\.gemini\antigravity\brain\d7ee2c58-dcf7-4b0c-9a3f-aa49020150f3\scratch"
prompt_text = open(os.path.join(SCRATCH, "p3v3_r1_prereg_prompt.txt"), "r", encoding="utf-8").read()

tmp_claude = os.path.join(SCRATCH, "p3v3_r1_prereg_claude_opus.md")
tmp_codex = os.path.join(SCRATCH, "p3v3_r1_prereg_chatgpt_gpt61.md")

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
    proc = subprocess.run(cmd, cwd=P3V3, input=prompt_text, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    open(tmp_claude, "w", encoding="utf-8", newline="\n").write(proc.stdout)
    return ("claude_opus", proc.returncode, len(proc.stdout), round(time.time() - t0, 1), proc.stderr[:200])

def run_codex():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\AppData\Roaming\npm\codex.cmd",
        "exec", "-m", "gpt-6.1-sol", "-c", "model_reasoning_effort=medium",
        "--sandbox", "read-only", "--skip-git-repo-check", "-C", P3V3, "-o", tmp_codex, "-",
    ]
    proc = subprocess.run(cmd, input=prompt_text, cwd=P3V3, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    sz = os.path.getsize(tmp_codex) if os.path.exists(tmp_codex) else 0
    return ("chatgpt_gpt61", proc.returncode, sz, round(time.time() - t0, 1), proc.stderr[:200])

print("Launching STRICTLY BLIND P3-v3 R1 Pre-Unblinding Review (Claude Opus + ChatGPT gpt-6.1-sol)...", flush=True)
with ThreadPoolExecutor(max_workers=2) as ex:
    f1, f2 = ex.submit(run_claude), ex.submit(run_codex)
    for r in (f1.result(), f2.result()):
        print("DONE:", r, flush=True)

if os.path.exists(tmp_claude) and os.path.getsize(tmp_claude) > 200:
    shutil.copy2(tmp_claude, os.path.join(P3V3, "r1_prereg_claude_opus.md"))
if os.path.exists(tmp_codex) and os.path.getsize(tmp_codex) > 200:
    shutil.copy2(tmp_codex, os.path.join(P3V3, "r1_prereg_chatgpt_gpt61.md"))
print("Saved both strictly blind R1 pre-unblinding reviews!", flush=True)
