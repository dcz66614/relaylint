"""Stdio tee for a RelayLint MCP server, for live-host adoption evidence.

Forwards newline-delimited JSON-RPC between an MCP client (stdin/stdout)
and the real RelayLint MCP server subprocess, appending every line to a
JSONL log (direction + timestamp + parsed payload). The log proves which
tools a live host actually invoked, with which arguments, and what the
server returned. It never modifies traffic and never fabricates a call:
a tool absent from the log was not invoked.

Usage (invoked by the host, e.g. via `codex mcp add`):
    python mcp_log_wrapper.py --root <evidence-root> --log <log.jsonl>
        [--server-python <python>] [--pythonpath <path>]

The server command is: <server-python> -m relaylint serve --root <root>
with PYTHONPATH=<pythonpath> (defaults to <repo>/src, resolved from this
file's location: tools/ -> repo/src).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path


def _utcnow() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def main() -> int:
    parser = argparse.ArgumentParser(prog="mcp_log_wrapper")
    parser.add_argument("--root", required=True)
    parser.add_argument("--log", required=True)
    parser.add_argument("--server-python", default=sys.executable)
    parser.add_argument("--pythonpath", default=None)
    args = parser.parse_args()

    repo_src = str(Path(__file__).resolve().parents[1] / "src")
    pythonpath = args.pythonpath or repo_src
    log_path = Path(args.log)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    env = dict(os.environ)
    env["PYTHONPATH"] = pythonpath + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    env["PYTHONIOENCODING"] = "utf-8"

    log_fh = log_path.open("a", encoding="utf-8")
    lock = threading.Lock()

    def log(direction: str, raw: bytes) -> None:
        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception:
            payload = {"_unparsed": raw.decode("utf-8", "replace")}
        with lock:
            log_fh.write(json.dumps(
                {"ts": _utcnow(), "direction": direction, "payload": payload},
                ensure_ascii=False) + "\n")
            log_fh.flush()

    server = subprocess.Popen(
        [args.server_python, "-m", "relaylint", "serve", "--root", args.root],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=env)

    def pump(src, dst, direction):
        try:
            for line in src:
                log(direction, line)
                dst.write(line)
                dst.flush()
        except (BrokenPipeError, ValueError):
            pass
        finally:
            try:
                dst.flush()
            except (BrokenPipeError, ValueError):
                pass

    t_in = threading.Thread(target=pump, args=(sys.stdin.buffer, server.stdin, "client->server"), daemon=True)
    t_out = threading.Thread(target=pump, args=(server.stdout, sys.stdout.buffer, "server->client"), daemon=True)
    t_in.start()
    t_out.start()
    try:
        rc = server.wait()
    except KeyboardInterrupt:
        server.terminate()
        rc = server.wait()
    try:
        sys.stdout.buffer.flush()
    except BrokenPipeError:
        pass
    log_fh.close()
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
