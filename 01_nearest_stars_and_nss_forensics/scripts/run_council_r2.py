"""
Launch Round-2 Independent Adversarial Cross-Audit in parallel:
  - Claude Opus (--model opus --effort high)
  - OpenAI Codex (gpt-6.1-sol, model_reasoning_effort=high)
"""
import os
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206"
COUNCIL = os.path.join(BASE, "council")
PROMPT_PATH = os.path.join(COUNCIL, "council_r2_prompt.txt")

with open(PROMPT_PATH, "r", encoding="utf-8") as f:
    prompt_text = f.read()


def run_claude():
    t0 = time.time()
    out_md = os.path.join(COUNCIL, "r2_claude_opus.md")
    err_log = os.path.join(COUNCIL, "r2_claude_opus.err.log")
    cmd = [
        r"C:\Users\OFFICE3\.local\bin\claude.exe",
        "-p",
        "--no-session-persistence",
        "--permission-mode", "dontAsk",
        "--allowedTools", "Read,Glob,Grep",
        "--model", "opus",
        "--effort", "high",
        "--output-format", "text",
        "--",
        prompt_text,
    ]
    proc = subprocess.run(
        cmd,
        cwd=BASE,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=360,
    )
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(proc.stdout)
    with open(err_log, "w", encoding="utf-8") as f:
        f.write(proc.stderr)
    return ("claude_opus", proc.returncode, len(proc.stdout), round(time.time() - t0, 1))


def run_codex():
    t0 = time.time()
    out_md = os.path.join(COUNCIL, "r2_chatgpt_gpt61.md")
    err_log = os.path.join(COUNCIL, "r2_chatgpt_gpt61.err.log")
    cmd = [
        r"C:\Users\OFFICE3\AppData\Roaming\npm\codex.cmd",
        "exec",
        "-m", "gpt-6.1-sol",
        "-c", "model_reasoning_effort=high",
        "--sandbox", "read-only",
        "--skip-git-repo-check",
        "-C", BASE,
        "-o", out_md,
        "-",
    ]
    proc = subprocess.run(
        cmd,
        input=prompt_text,
        cwd=BASE,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=480,
    )
    with open(err_log, "w", encoding="utf-8") as f:
        f.write(proc.stderr)
    sz = os.path.getsize(out_md) if os.path.exists(out_md) else 0
    return ("codex_gpt61", proc.returncode, sz, round(time.time() - t0, 1))


if __name__ == "__main__":
    import sys
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    if which == "claude":
        print("Starting Round-2 Audit (Claude Opus)...", flush=True)
        print("FINISHED:", run_claude(), flush=True)
    elif which == "codex":
        print("Starting Round-2 Audit (Codex gpt-6.1-sol)...", flush=True)
        print("FINISHED:", run_codex(), flush=True)
    else:
        print("Starting parallel Round-2 Audit (Claude Opus + Codex gpt-6.1-sol)...", flush=True)
        with ThreadPoolExecutor(max_workers=2) as ex:
            futs = [ex.submit(run_claude), ex.submit(run_codex)]
            for fut in futs:
                print("FINISHED:", fut.result(), flush=True)
