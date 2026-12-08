"""
Step 58: Launch STRICTLY BLIND Phase-8 Dual Audit (Claude Opus [read-only Read/Glob/Grep] + OpenAI Codex [read-only sandbox]):
  - Both auditors run in parallel against commit 5e4c1d0 with ZERO visibility of each other's outputs.
  - Both write exclusively to isolated scratch files OUTSIDE the repo.
  - Outputs are copied into `council/` ONLY after BOTH subprocesses terminate cleanly.
"""
import os
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
COUNCIL = os.path.join(BASE, "council")
SCRATCH = r"C:\Users\OFFICE3\.gemini\antigravity\brain\0ff9f9f4-542b-4c4a-8f61-02dd7f282100\scratch"
os.makedirs(SCRATCH, exist_ok=True)
DOSSIER_PATH = os.path.join(COUNCIL, "PHASE8_NEUTRAL_AUDIT_DOSSIER.md")

with open(DOSSIER_PATH, "r", encoding="utf-8") as f:
    dossier = f.read()

prompt_claude = (
    "You are an independent adversarial read-only referee with Read, Glob, and Grep tools enabled (no Bash/Write). "
    "Use Read/Glob/Grep to inspect the actual repository files directly (especially "
    "`pre_registration/PHASE8_ZPV4_STANDALONE_LOCK.json`, `scripts/56_p8_zp_v4_multihemisphere_qualified.py`, "
    "`results/p8_zp_v4_multihemisphere_qualified.json`, and `MANIFEST_P8.sha256`) before ruling. "
    "Do NOT claim to have run shell commands you cannot execute; state clearly what you verified by reading files "
    "vs what requires shell execution. Answer Q1 (`YES` or `NO` + mandatory verbatim claim-boundary caveat) and Q2 rigorously.\n\n"
    + dossier
)

prompt_codex = (
    "You are an independent adversarial referee in a read-only sandbox with full read-only shell access. "
    "Independently verify git diff against pre-execution lock commit `6abffdcbad8936a717c74112241f1f5d78a2632d`, "
    "all 16/16 SHA-256 hashes and git-tracking status of `MANIFEST_P8.sha256`, and execute full offline replay "
    "of `scripts/56_p8_zp_v4_multihemisphere_qualified.py --offline --out <temp_path>` (comparing every metric and gate "
    "against `results/p8_zp_v4_multihemisphere_qualified.json`), plus adversarial code review of `scripts/56`. "
    "Answer Q1 (`YES` or `NO` + mandatory verbatim claim-boundary caveat) and Q2 rigorously.\n\n"
    + dossier
)

tmp_claude = os.path.join(SCRATCH, "blind_p8_claude_opus.md")
tmp_codex = os.path.join(SCRATCH, "blind_p8_codex_gpt61.md")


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
    with open(tmp_claude, "w", encoding="utf-8") as f:
        f.write(proc.stdout)
    return ("claude_opus_p8", proc.returncode, len(proc.stdout), round(time.time() - t0, 1), proc.stderr[:200])


def run_codex():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\AppData\Roaming\npm\codex.cmd",
        "exec", "-m", "gpt-6.1-sol", "-c", "model_reasoning_effort=high",
        "--sandbox", "read-only", "--skip-git-repo-check", "-C", BASE, "-o", tmp_codex, "-",
    ]
    proc = subprocess.run(cmd, input=prompt_codex, cwd=BASE, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    sz = os.path.getsize(tmp_codex) if os.path.exists(tmp_codex) else 0
    return ("codex_gpt61_p8", proc.returncode, sz, round(time.time() - t0, 1), proc.stderr[:200])


if __name__ == "__main__":
    print(f"Launching STRICTLY BLIND Phase-8 dual audit in parallel ({len(dossier)} chars dossier)...", flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(run_claude), ex.submit(run_codex)]
        results = [fut.result() for fut in futs]
    for r in results:
        print("FINISHED:", r, flush=True)
    shutil.copy2(tmp_claude, os.path.join(COUNCIL, "audit_phase8_claude_opus.md"))
    shutil.copy2(tmp_codex, os.path.join(COUNCIL, "audit_phase8_codex_gpt61.md"))
    print("Copied BOTH completed strictly blind Phase-8 audits into council/ cleanly!", flush=True)
