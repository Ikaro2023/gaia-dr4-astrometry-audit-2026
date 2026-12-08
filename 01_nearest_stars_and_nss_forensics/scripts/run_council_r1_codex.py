import subprocess, sys
from pathlib import Path

BASE = Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\kervella_gaia_dr4_ddra_20261206")
PROMPT = (BASE / "council_r1_prompt.txt").read_text(encoding="utf-8")
COUNCIL_DIR = BASE / "council"
COUNCIL_DIR.mkdir(exist_ok=True)

who = sys.argv[1]
if who == "chatgpt":
    out = COUNCIL_DIR / "r1_chatgpt_gpt61.md"
    err = COUNCIL_DIR / "r1_chatgpt_gpt61.err.log"
    direct_prompt = (
        "IMPORTANT EXECUTION CONSTRAINT: Do NOT run shell commands, do NOT inspect workspace files, "
        "do NOT invoke tools. Answer directly, concisely, and rigorously from the empirical facts provided below.\n\n"
        + PROMPT
    )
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
    res = subprocess.run(cmd, cwd=str(BASE), input=direct_prompt, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=480)
    err.write_text(res.stderr + "\n---STDOUT---\n" + res.stdout, encoding="utf-8")
    sz = out.stat().st_size if out.exists() else 0
    print(f"CHATGPT R1 exit={res.returncode}, bytes={sz} -> {out}")
    sys.exit(res.returncode)
