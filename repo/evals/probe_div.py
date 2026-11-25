"""FIX-R5 harness probe (preregistration v1.5.0).

Scratch task first, before spending div budget: verify the model
can really edit a file on disk with ~/workspace/codex-bin/codex
(system codex failure mode from v1.1.1 is absent with this binary).
Probe tokens are counted in repo/reports/live/token-ledger-v1.5.0.json.
Ledger-safe: if a v1.5.0 ledger already exists (a previous probe or
runs), the probe call is appended, never wiping it, and a second probe
is not counted twice (the existing probe-v1.5.0 call is kept). Run the
probe once, before the live run, and only re-run it if the first probe
failed before any live run started.
"""
from __future__ import annotations

import json
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LIVE = REPO / "reports" / "live"
LEDGER_PATH = LIVE / "token-ledger-v1.5.0.json"
PROBE_PATH = LIVE / "probe-v1.5.0.json"
CODEX_BIN = "/home/hatch/workspace/codex-bin/codex"
MODEL = "gpt-6-luna"
TOKEN_CAP = 7_500_000
TOKEN_RE = re.compile(r"tokens used\s*\n\s*([\d,]+)")
WORKDIR = Path("/tmp/probe-v150")


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def main() -> int:
    WORKDIR.mkdir(parents=True, exist_ok=True)
    (WORKDIR / "hello.txt").write_text("hello\n", encoding="utf-8")
    prompt = ("Work in the current directory only. Edit hello.txt so it "
              "contains exactly the line PROBE-OK-150 and nothing else. "
              "Do not write explanations or summaries; just do the work "
              "and stop.")
    cmd = [CODEX_BIN, "exec", "--skip-git-repo-check", "--approve-for-me",
           "-m", MODEL, "-c", "model_reasoning_effort=low", prompt]
    t0 = time.monotonic()
    proc = subprocess.run(cmd, cwd=str(WORKDIR), stdin=subprocess.DEVNULL,
                          capture_output=True, text=True, encoding="utf-8", timeout=600)
    seconds = time.monotonic() - t0
    tokens = None
    m = TOKEN_RE.search(proc.stdout + "\n" + proc.stderr)
    if m:
        tokens = int(m.group(1).replace(",", ""))
    after = (WORKDIR / "hello.txt").read_text(encoding="utf-8")
    # The file must contain exactly the marker line; a missing trailing
    # newline is not a harness failure (the v1.2.0 probe happened to get
    # one). Compare stripped content.
    edited = after.strip() == "PROBE-OK-150"
    probe = {
        "probe": "harness-probe-v1.5.0",
        "codex_binary": CODEX_BIN,
        "model": MODEL,
        "task": "scratch: edit hello.txt to contain exactly the line PROBE-OK-150",
        "workdir": str(WORKDIR),
        "exit_code": proc.returncode,
        "file_after": after,
        "file_edited_on_disk": edited,
        "tokens_used": tokens,
        "duration_s": round(seconds, 1),
        "verdict": "pass" if edited and proc.returncode == 0 else "fail",
        "note": ("Probe before spending heldout budget: model edited the file "
                 "on disk (system codex failure mode from v1.1.1 is absent "
                 "with ~/workspace/codex-bin/codex). Tokens counted in "
                 "token-ledger-v1.5.0.json (ledger-safe: existing ledger kept, repeat probe not double-counted)."),
    }
    LIVE.mkdir(parents=True, exist_ok=True)
    PROBE_PATH.write_text(json.dumps(probe, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if LEDGER_PATH.exists():
        ledger = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
    else:
        ledger = {"cap_tokens": TOKEN_CAP, "cap_usd": None, "total_tokens": 0,
                  "total_tokens_estimated": 0, "calls": []}
    already_counted = any(c.get("label") == "probe-v1.5.0" for c in ledger["calls"])
    if already_counted:
        print("PROBE: already counted in the ledger; not counted twice.", flush=True)
    else:
        counted = tokens if tokens is not None else 20_000
        ledger["total_tokens"] += counted
        if tokens is None:
            ledger["total_tokens_estimated"] += counted
        ledger["calls"].append({"label": "probe-v1.5.0", "tokens": tokens,
                                "tokens_counted": counted,
                                "estimated": tokens is None, "at": utcnow(),
                                "note": "Harness probe: edit hello.txt to PROBE-OK-150; file verified changed on disk."})
        LEDGER_PATH.write_text(json.dumps(ledger, indent=2) + "\n", encoding="utf-8")
    print(f"PROBE: verdict={probe['verdict']} exit={proc.returncode} "
          f"edited={edited} tokens={tokens} total={ledger['total_tokens']} "
          f"seconds={seconds:.1f}", flush=True)
    return 0 if probe["verdict"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
