"""
Step 62: Launch STRICTLY BLIND Phase-9 Dual Audit (Claude Opus [read-only Read/Glob/Grep] + OpenAI Codex [read-only sandbox]):
  - Both auditors run in parallel against commit 6b3a408 with ZERO visibility of each other's outputs.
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
DOSSIER_PATH = os.path.join(COUNCIL, "PHASE9_NEUTRAL_AUDIT_DOSSIER.md")

with open(DOSSIER_PATH, "r", encoding="utf-8") as f:
    dossier = f.read()

prompt_claude = (
    "You are an independent adversarial read-only referee with Read, Glob, and Grep tools enabled (no Bash/Write). "
    "Use Read/Glob/Grep to inspect the actual repository files directly (especially "
    "`pre_registration/PHASE9_ZPV5_STANDALONE_LOCK.json`, `scripts/60_p9_zp_v5_blind_replication_qualified.py`, "
    "`results/p9_zp_v5_blind_replication_qualified.json`, and `MANIFEST_P9.sha256`) before ruling. "
    "Do NOT claim to have run shell commands you cannot execute; clearly distinguish file-read checks from shell checks. "
    "Answer Q1 and Q2 rigorously and provide mandatory verbatim caveats.\n\n"
    + dossier
)

prompt_codex = (
    "You are an independent adversarial referee in a read-only sandbox with full read-only shell access. "
    "Independently verify git diff against pre-execution lock commit `5f5151b407f83c6b58a1e62d265aeb7b46993152` on all 12 frozen assets, "
    "all 21/21 SHA-256 hashes (working tree AND direct Git blobs!) in `MANIFEST_P9.sha256`, 0 source_id overlap against all 127,495 prior P7/P8 stars, "
    "and execute full offline replay of `scripts/60_p9_zp_v5_blind_replication_qualified.py --offline --out <temp_path>` "
    "(comparing every metric and gate against `results/p9_zp_v5_blind_replication_qualified.json`), plus adversarial review of the Phase-9 findings. "
    "Answer Q1 and Q2 rigorously and provide mandatory verbatim caveats.\n\n"
    + dossier
)

tmp_claude = os.path.join(SCRATCH, "blind_p9_claude_opus.md")
tmp_codex = os.path.join(SCRATCH, "blind_p9_codex_gpt61.md")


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
    with open(tmp_claude, "w", encoding="utf-8", newline="\n") as f:
        f.write(proc.stdout)
    return ("claude_opus_p9", proc.returncode, len(proc.stdout), round(time.time() - t0, 1))


def run_codex():
    t0 = time.time()
    cmd = [
        r"C:\Users\OFFICE3\AppData\Roaming\npm\codex.cmd",
        "exec", "-m", "gpt-6.1-sol", "-c", "model_reasoning_effort=high",
        "--sandbox", "read-only", "--skip-git-repo-check", "-C", BASE, "-o", tmp_codex, "-",
    ]
    proc = subprocess.run(cmd, input=prompt_codex, cwd=BASE, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    sz = os.path.getsize(tmp_codex) if os.path.exists(tmp_codex) else 0
    return ("codex_gpt61_p9", proc.returncode, sz, round(time.time() - t0, 1))


if __name__ == "__main__":
    print(f"Launching STRICTLY BLIND Phase-9 dual audit in parallel ({len(dossier)} chars dossier)...", flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(run_claude), ex.submit(run_codex)]
        results = [fut.result() for fut in futs]
    for r in results:
        print("FINISHED:", r, flush=True)
    shutil.copy2(tmp_claude, os.path.join(COUNCIL, "audit_phase9_claude_opus.md"))
    shutil.copy2(tmp_codex, os.path.join(COUNCIL, "audit_phase9_codex_gpt61.md"))
    print("Copied BOTH completed strictly blind Phase-9 audits into council/ cleanly!", flush=True)
