"""Run Claude Opus Round-2 blind independent audit via stdin with --tools "" (no Win32 arg limit, no tool stalling)."""
import os, subprocess, time

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206"
COUNCIL = os.path.join(BASE, "council")
PROMPT_PATH = os.path.join(COUNCIL, "council_r2_prompt.txt")
OUT_MD = os.path.join(COUNCIL, "r2_claude_opus.md")
ERR_LOG = os.path.join(COUNCIL, "r2_claude_opus.err.log")

with open(PROMPT_PATH, "r", encoding="utf-8") as f:
    prompt_text = f.read()

t0 = time.time()
cmd = [
    r"C:\Users\OFFICE3\.local\bin\claude.exe",
    "-p",
    "--no-session-persistence",
    "--tools", "",
    "--model", "opus",
    "--effort", "high",
    "--output-format", "text",
]
print(f"Launching Claude Opus via stdin ({len(prompt_text)} chars, --tools '')...", flush=True)
proc = subprocess.run(
    cmd,
    cwd=BASE,
    input=prompt_text,
    capture_output=True,
    text=True,
    encoding="utf-8",
    errors="replace",
    timeout=480,
)
with open(OUT_MD, "w", encoding="utf-8") as f:
    f.write(proc.stdout)
with open(ERR_LOG, "w", encoding="utf-8") as f:
    f.write(proc.stderr)
print(f"CLAUDE R2 DONE: rc={proc.returncode}, bytes={len(proc.stdout)}, elapsed={time.time()-t0:.1f}s -> {OUT_MD}", flush=True)
