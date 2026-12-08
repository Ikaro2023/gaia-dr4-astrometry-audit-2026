import subprocess, sys
from pathlib import Path

BASE = Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206")
PROMPT = (BASE / "council_r1_prompt.txt").read_text(encoding="utf-8")
COUNCIL_DIR = BASE / "council"
COUNCIL_DIR.mkdir(exist_ok=True)

who = sys.argv[1]
if who == "claude":
    out = COUNCIL_DIR / "r1_claude_opus.md"
    err = COUNCIL_DIR / "r1_claude_opus.err.log"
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
        PROMPT,
    ]
    res = subprocess.run(cmd, cwd=str(BASE), stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=360)
    out.write_text(res.stdout, encoding="utf-8")
    err.write_text(res.stderr, encoding="utf-8")
    print(f"CLAUDE R1 exit={res.returncode}, bytes={len(res.stdout)} -> {out}")
elif who == "chatgpt":
    out = COUNCIL_DIR / "r1_chatgpt_gpt61.md"
    err = COUNCIL_DIR / "r1_chatgpt_gpt61.err.log"
    cmd = [
        r"C:\Users\OFFICE3\AppData\Roaming\npm\codex.cmd",
        "exec",
        "-m", "gpt-6.1-sol",
        "-c", "model_reasoning_effort=high",
        "--sandbox", "read-only",
        "--skip-git-repo-check",
        "-C", str(BASE),
        "-o", str(out),
        "-",
    ]
    res = subprocess.run(cmd, cwd=str(BASE), input=PROMPT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=360)
    err.write_text(res.stderr + "\n---STDOUT---\n" + res.stdout, encoding="utf-8")
    sz = out.stat().st_size if out.exists() else 0
    print(f"CHATGPT R1 exit={res.returncode}, bytes={sz} -> {out}")
sys.exit(res.returncode)
