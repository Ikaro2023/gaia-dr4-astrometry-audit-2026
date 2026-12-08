"""
Step 53b: Run STRICTLY BLIND Claude Opus Phase-7 audit with genuine read-only file tools (`Read,Glob,Grep`).
Note: The initial `--tools ""` run hallucinated nonexistent files (`data/` empty, `MemoryError`, `1a2b3c...`)
because Q3 invited filesystem checks without providing file-reading tools. To maintain strict blindness,
we remove all Phase-7 audit files from `council/` before launching Claude Opus with read-only `Read,Glob,Grep`,
write output to isolated scratch outside the repo, and restore both final audits into `council/` only after exit.
"""
import os, shutil, subprocess, time

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
COUNCIL = os.path.join(BASE, "council")
SCRATCH = r"C:\Users\OFFICE3\.gemini\antigravity\brain\0ff9f9f4-542b-4c4a-8f61-02dd7f282100\scratch"
DOSSIER_PATH = os.path.join(COUNCIL, "PHASE7_NEUTRAL_AUDIT_DOSSIER.md")

# 1. Move any existing Phase-7 audit files OUT of council/ BEFORE launching Claude (strict blindness!)
for fn in ["audit_phase7_codex_gpt61.md", "audit_phase7_claude_opus.md"]:
    src = os.path.join(COUNCIL, fn)
    if os.path.exists(src):
        shutil.move(src, os.path.join(SCRATCH, "saved_" + fn))
        print(f"Moved {fn} out of repo into scratch for strict blindness.", flush=True)

with open(DOSSIER_PATH, "r", encoding="utf-8") as f:
    dossier = f.read()

prompt = (
    "You are an independent read-only referee with Read, Glob, and Grep tools enabled (no Bash/Write). "
    "Use Read/Glob/Grep to inspect the actual repository files directly before ruling; do not claim to have run "
    "shell commands that you did not execute. Evaluate Q1 and Q2 independently on their exact standalone lock files.\n\n"
    + dossier
)

tmp_out = os.path.join(SCRATCH, "blind_p7_claude_opus_readonly.md")
t0 = time.time()
cmd = [
    r"C:\Users\OFFICE3\.local\bin\claude.exe",
    "-p", "--no-session-persistence",
    "--tools", "Read,Glob,Grep",
    "--allowedTools", "Read,Glob,Grep",
    "--permission-mode", "dontAsk",
    "--model", "opus", "--effort", "medium", "--output-format", "text",
]
print("Launching STRICTLY BLIND Claude Opus (read-only Read/Glob/Grep)...", flush=True)
proc = subprocess.run(cmd, cwd=BASE, input=prompt, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=420)
with open(tmp_out, "w", encoding="utf-8") as f:
    f.write(proc.stdout)
print(f"FINISHED Claude Opus read-only audit: rc={proc.returncode}, chars={len(proc.stdout)}, elapsed={time.time()-t0:.1f}s", flush=True)
if proc.stderr.strip():
    print("STDERR:", proc.stderr[:500], flush=True)

# 2. Restore Codex audit + copy new grounded Claude audit + archive discarded --tools "" hallucination transparently!
shutil.copy2(os.path.join(SCRATCH, "saved_audit_phase7_codex_gpt61.md"), os.path.join(COUNCIL, "audit_phase7_codex_gpt61.md"))
shutil.copy2(os.path.join(SCRATCH, "saved_audit_phase7_claude_opus.md"), os.path.join(COUNCIL, "audit_phase7_claude_opus_notools_hallucinated_archived.md"))
shutil.copy2(tmp_out, os.path.join(COUNCIL, "audit_phase7_claude_opus.md"))
print("Restored Codex audit & saved grounded read-only Claude Opus audit into council/ cleanly!", flush=True)
