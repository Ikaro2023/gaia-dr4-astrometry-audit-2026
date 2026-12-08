"""
Step 43: Launch STRICTLY BLIND Final Confirmation Dual Audit on Phase-5 v3 + 6th-Holdout Replication Addendum:
  - Writes outputs to isolated scratch paths outside repo while running; copies to council/ ONLY after both finish.
"""
import os, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
COUNCIL = os.path.join(BASE, "council")
SCRATCH = r"C:\Users\OFFICE3\.gemini\antigravity\brain\0ff9f9f4-542b-4c4a-8f61-02dd7f282100\scratch"
DOSSIER_PATH = os.path.join(COUNCIL, "PHASE5_V3_REPLICATION_ADDENDUM_DOSSIER.md")

with open(DOSSIER_PATH, "r", encoding="utf-8") as f:
    prompt_text = f.read()

tmp_claude = os.path.join(SCRATCH, "blind_p5rep_claude_opus.md")
tmp_codex = os.path.join(SCRATCH, "blind_p5rep_codex_gpt61.md")


def run_claude():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\.local\bin\claude.exe",
        "-p", "--no-session-persistence", "--tools", "",
        "--model", "opus", "--effort", "medium", "--output-format", "text",
    ]
    proc = subprocess.run(cmd, cwd=BASE, input=prompt_text, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=420)
    with open(tmp_claude, "w", encoding="utf-8") as f: f.write(proc.stdout)
    return ("claude_opus_p5rep", proc.returncode, len(proc.stdout), round(time.time() - t0, 1))


def run_codex():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\AppData\Roaming\npm\codex.cmd",
        "exec", "-m", "gpt-6.1-sol", "-c", "model_reasoning_effort=high",
        "--sandbox", "read-only", "--skip-git-repo-check", "-C", BASE, "-o", tmp_codex, "-",
    ]
    proc = subprocess.run(cmd, input=prompt_text, cwd=BASE, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=720)
    sz = os.path.getsize(tmp_codex) if os.path.exists(tmp_codex) else 0
    return ("codex_gpt61_p5rep", proc.returncode, sz, round(time.time() - t0, 1))


if __name__ == "__main__":
    print(f"Launching STRICTLY BLIND Phase-5 6th-holdout confirmation dual audit ({len(prompt_text)} chars)...", flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(run_claude), ex.submit(run_codex)]
        results = [fut.result() for fut in futs]
    for r in results:
        print("FINISHED:", r, flush=True)
    shutil.copy2(tmp_claude, os.path.join(COUNCIL, "audit_phase5_v3rep_claude_opus.md"))
    shutil.copy2(tmp_codex, os.path.join(COUNCIL, "audit_phase5_v3rep_codex_gpt61.md"))
    print("Copied both completed final confirmation audits into council/ cleanly!", flush=True)
