import os, subprocess, time
BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
COUNCIL = os.path.join(BASE, "council")
PROMPT_PATH = os.path.join(COUNCIL, "frontier_audit_dossier_prompt.txt")
OUT_MD = os.path.join(COUNCIL, "audit_claude_opus_frontiers.md")
ERR_LOG = os.path.join(COUNCIL, "audit_claude_opus_frontiers.err.log")

with open(PROMPT_PATH, "r", encoding="utf-8") as f:
    prompt_text = f.read()

# Keep dossier 100% identical to Codex; add concise formatting cap so Opus finishes cleanly in ~2-3 min!
prompt_text += "\n\nFORMAT REQUIREMENT: Be brutally thorough on every P0/P1 flaw across all tracks, but write densely (<= 3,000 words total, bullet tables, zero filler prose)."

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
print(f"Launching Claude Opus high ({len(prompt_text)} chars, timeout=720s)...", flush=True)
proc = subprocess.run(
    cmd, cwd=BASE, input=prompt_text, capture_output=True, text=True,
    encoding="utf-8", errors="replace", timeout=720,
)
with open(OUT_MD, "w", encoding="utf-8") as f:
    f.write(proc.stdout)
with open(ERR_LOG, "w", encoding="utf-8") as f:
    f.write(proc.stderr)
print(f"CLAUDE OPUS DONE: rc={proc.returncode}, bytes={len(proc.stdout)}, elapsed={time.time()-t0:.1f}s -> {OUT_MD}", flush=True)
