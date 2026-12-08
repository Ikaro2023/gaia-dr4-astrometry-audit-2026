"""Retry blind Claude Opus Phase-4 audit on the exact same untouched dossier (effort=medium to prevent 720s stall)."""
import os, subprocess, time

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
COUNCIL = os.path.join(BASE, "council")
DOSSIER_PATH = os.path.join(COUNCIL, "PHASE4_AUDIT_DOSSIER_20261207.md")
with open(DOSSIER_PATH, "r", encoding="utf-8") as f:
    prompt_text = f.read()

t0 = time.time()
out_md = os.path.join(COUNCIL, "audit_phase4_claude_opus.md")
err_log = os.path.join(COUNCIL, "audit_phase4_claude_opus.err.log")
cmd = [
    r"C:\Users\OFFICE3\.local\bin\claude.exe",
    "-p", "--no-session-persistence", "--tools", "",
    "--model", "opus", "--effort", "medium", "--output-format", "text",
]
proc = subprocess.run(cmd, cwd=BASE, input=prompt_text, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=360)
with open(out_md, "w", encoding="utf-8") as f: f.write(proc.stdout)
with open(err_log, "w", encoding="utf-8") as f: f.write(proc.stderr)
print(f"FINISHED claude_opus_p4: rc={proc.returncode}, chars={len(proc.stdout)}, elapsed={time.time()-t0:.1f}s", flush=True)
