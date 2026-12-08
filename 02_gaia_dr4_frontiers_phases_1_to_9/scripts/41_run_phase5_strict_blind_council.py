"""
Step 41: Launch STRICTLY BLIND Parallel Dual Audit on Phase-5 v3 Neutral Dossier:
  - Writes outputs to SEPARATE scratch paths OUTSIDE the git repository while both run,
    guaranteeing neither auditor can see the other's file on disk during execution!
  - Copies outputs into `council/` ONLY after BOTH subprocesses have terminated.
"""
import os, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
COUNCIL = os.path.join(BASE, "council")
SCRATCH = r"C:\Users\OFFICE3\.gemini\antigravity\brain\0ff9f9f4-542b-4c4a-8f61-02dd7f282100\scratch"
os.makedirs(SCRATCH, exist_ok=True)
DOSSIER_PATH = os.path.join(COUNCIL, "PHASE5_V3_NEUTRAL_AUDIT_DOSSIER.md")

with open(DOSSIER_PATH, "r", encoding="utf-8") as f:
    prompt_text = f.read()

tmp_claude = os.path.join(SCRATCH, "blind_p5_claude_opus.md")
tmp_claude_err = os.path.join(SCRATCH, "blind_p5_claude_opus.err.log")
tmp_codex = os.path.join(SCRATCH, "blind_p5_codex_gpt61.md")
tmp_codex_err = os.path.join(SCRATCH, "blind_p5_codex_gpt61.err.log")


def run_claude():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\.local\bin\claude.exe",
        "-p", "--no-session-persistence", "--tools", "",
        "--model", "opus", "--effort", "medium", "--output-format", "text",
    ]
    proc = subprocess.run(cmd, cwd=BASE, input=prompt_text, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=420)
    with open(tmp_claude, "w", encoding="utf-8") as f: f.write(proc.stdout)
    with open(tmp_claude_err, "w", encoding="utf-8") as f: f.write(proc.stderr)
    return ("claude_opus_p5", proc.returncode, len(proc.stdout), round(time.time() - t0, 1))


def run_codex():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\AppData\Roaming\npm\codex.cmd",
        "exec", "-m", "gpt-6.1-sol", "-c", "model_reasoning_effort=high",
        "--sandbox", "read-only", "--skip-git-repo-check", "-C", BASE, "-o", tmp_codex, "-",
    ]
    proc = subprocess.run(cmd, input=prompt_text, cwd=BASE, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=720)
    with open(tmp_codex_err, "w", encoding="utf-8") as f: f.write(proc.stderr)
    sz = os.path.getsize(tmp_codex) if os.path.exists(tmp_codex) else 0
    return ("codex_gpt61_p5", proc.returncode, sz, round(time.time() - t0, 1))


if __name__ == "__main__":
    print(f"Launching STRICTLY BLIND Phase-5 v3 dual audit ({len(prompt_text)} chars, outputs isolated in scratch)...", flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(run_claude), ex.submit(run_codex)]
        results = [fut.result() for fut in futs]
    for r in results:
        print("FINISHED:", r, flush=True)
    shutil.copy2(tmp_claude, os.path.join(COUNCIL, "audit_phase5_v3_claude_opus.md"))
    shutil.copy2(tmp_codex, os.path.join(COUNCIL, "audit_phase5_v3_codex_gpt61.md"))
    print("Copied both completed blind audits into council/ cleanly!", flush=True)
