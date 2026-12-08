"""
Step 7: Strictly Blind Round-2 Post-Verification Dual Audit
Runs Claude Opus (--model opus --effort high, read-only Read/Glob/Grep) AND
OpenAI Codex / ChatGPT (gpt-6.1-sol, reasoning medium, read-only sandbox)
STRICTLY IN PARALLEL against council/R2_RADICAL_AUDIT_DOSSIER.md.
"""
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_radical_methods_20261208")
DOSSIER = BASE / "council" / "R2_RADICAL_AUDIT_DOSSIER.md"
OUT_CLAUDE = BASE / "council" / "r2_audit_claude_opus.md"
OUT_CODEX = BASE / "council" / "r2_audit_chatgpt_gpt61.md"

CLAUDE_EXE = r"C:\Users\OFFICE3\.local\bin\claude.exe"
CODEX_CMD = r"C:\Users\OFFICE3\AppData\Roaming\npm\codex.cmd"

PROMPT_HEADER = (
    "You are a strictly blind, independent adversarial auditor for a scientific DDRA verification package.\n"
    "Read the dossier below and perform targeted read-only spot-checks on the cited scripts, JSON files, "
    "and Lean 4 file in C:\\Users\\OFFICE3\\.gemini\\antigravity\\scratch\\gaia_dr4_radical_methods_20261208 "
    "(keep file reads concise and targeted, ~3-6 quick reads max, to finish cleanly without stalling).\n"
    "Check every mathematical formula, statistical assumption, Lean 4 theorem statement, and DDRA claim boundary.\n"
    "Output structured markdown with: (1) Verified vs Suspect Numbers/Formulas, (2) Lean 4 Audit, "
    "(3) DDRA Epistemic & Claim-Boundary Audit, (4) Severity-Tagged Findings (P0/P1/P2), and "
    "(5) Binding Verdict (APPROVE_FOR_DDRA_COMMIT or HOLD_PENDING_FIXES).\n\n"
)


def run_claude(prompt: str):
    t0 = time.perf_counter()
    cmd = [
        CLAUDE_EXE, "-p", "--no-session-persistence",
        "--tools", "Read,Glob,Grep",
        "--allowedTools", "Read,Glob,Grep",
        "--permission-mode", "dontAsk",
        "--model", "opus",
        "--effort", "high",
        "--output-format", "text",
    ]
    res = subprocess.run(cmd, input=prompt, cwd=str(BASE), capture_output=True, text=True, encoding="utf-8", errors="replace")
    dt = time.perf_counter() - t0
    OUT_CLAUDE.write_text(res.stdout, encoding="utf-8")
    return ("claude_opus", res.returncode, dt, len(res.stdout), res.stderr[:400])


def run_codex(prompt: str):
    t0 = time.perf_counter()
    cmd = [
        CODEX_CMD, "exec",
        "-m", "gpt-6.1-sol",
        "-c", "model_reasoning_effort=medium",
        "--sandbox", "read-only",
        "--skip-git-repo-check",
        "-C", str(BASE),
        "-o", str(OUT_CODEX),
        "-",
    ]
    res = subprocess.run(cmd, input=prompt, cwd=str(BASE), capture_output=True, text=True, encoding="utf-8", errors="replace")
    dt = time.perf_counter() - t0
    size = OUT_CODEX.stat().st_size if OUT_CODEX.exists() else 0
    return ("chatgpt_gpt61", res.returncode, dt, size, res.stderr[:400])


def main():
    prompt = PROMPT_HEADER + DOSSIER.read_text(encoding="utf-8")
    print(f"Launching strictly blind R2 dual audit (dossier={len(prompt)} chars)...", flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        f_cl = ex.submit(run_claude, prompt)
        f_cx = ex.submit(run_codex, prompt)
        for fut in (f_cl, f_cx):
            name, rc, dt, sz, err = fut.result()
            print(f"  [{name}] rc={rc} | {dt:.1f}s | {sz} bytes", flush=True)
            if rc != 0 or sz < 200:
                print(f"    STDERR: {err}", flush=True)
    print("BLIND R2 DUAL AUDIT COMPLETE.", flush=True)


if __name__ == "__main__":
    main()
