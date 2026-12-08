"""
Step 7: Launch Parallel Blind Adversarial Cross-Audit on the ENTIRE Gaia DR4 Frontiers Program:
  - Auditor #1: Claude Opus (`--model opus --effort high --tools ""`, via stdin)
  - Auditor #2: OpenAI Codex (`gpt-6.1-sol`, `model_reasoning_effort=high`, `--sandbox read-only`, via stdin)
"""
import os, sys, subprocess, time
from concurrent.futures import ThreadPoolExecutor

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
COUNCIL = os.path.join(BASE, "council")
os.makedirs(COUNCIL, exist_ok=True)
PROMPT_PATH = os.path.join(COUNCIL, "frontier_audit_dossier_prompt.txt")

with open(PROMPT_PATH, "r", encoding="utf-8") as f:
    prompt_text = f.read()


def run_claude():
    t0 = time.time()
    out_md = os.path.join(COUNCIL, "audit_claude_opus_frontiers.md")
    err_log = os.path.join(COUNCIL, "audit_claude_opus_frontiers.err.log")
    cmd = [
        r"C:\Users\OFFICE3\.local\bin\claude.exe",
        "-p",
        "--no-session-persistence",
        "--tools", "",
        "--model", "opus",
        "--effort", "high",
        "--output-format", "text",
    ]
    proc = subprocess.run(
        cmd, cwd=BASE, input=prompt_text, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=480,
    )
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(proc.stdout)
    with open(err_log, "w", encoding="utf-8") as f:
        f.write(proc.stderr)
    return ("claude_opus", proc.returncode, len(proc.stdout), round(time.time() - t0, 1))


def run_codex():
    t0 = time.time()
    out_md = os.path.join(COUNCIL, "audit_codex_gpt61_frontiers.md")
    err_log = os.path.join(COUNCIL, "audit_codex_gpt61_frontiers.err.log")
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
        cmd, input=prompt_text, cwd=BASE, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=480,
    )
    with open(err_log, "w", encoding="utf-8") as f:
        f.write(proc.stderr)
    sz = os.path.getsize(out_md) if os.path.exists(out_md) else 0
    return ("codex_gpt61", proc.returncode, sz, round(time.time() - t0, 1))


if __name__ == "__main__":
    print(f"Launching parallel blind cross-audit ({len(prompt_text)} chars)...", flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(run_claude), ex.submit(run_codex)]
        for fut in futs:
            print("FINISHED:", fut.result(), flush=True)
