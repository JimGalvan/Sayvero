"""Start the sample assistant: mock mail server, then the LangGraph dev server.

Replaces the course's bash start.sh — no bash, lsof, or curl, so it runs the
same on Windows, macOS, and Linux.

    uv run python scripts/dev.py              # local filesystem backend
    uv run python scripts/dev.py --sandbox    # LangSmith sandbox backend
    uv run python scripts/dev.py --no-mail    # skip the mail server

Any other arguments are passed through to `langgraph dev`.
"""

from __future__ import annotations

import argparse
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSISTANT = ROOT / "sample" / "assistant"
MAIL_SERVER = ASSISTANT / "mcp" / "server.py"

STARTUP_TIMEOUT = 20.0
POLL_INTERVAL = 0.25


def _port_open(port: int, host: str = "127.0.0.1") -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        return sock.connect_ex((host, port)) == 0


def _wait_for_port(port: int, timeout: float = STARTUP_TIMEOUT) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if _port_open(port):
            return True
        time.sleep(POLL_INTERVAL)
    return False


def _start_mail_server(port: int) -> subprocess.Popen | None:
    if _port_open(port):
        print(f"Mail server already listening on port {port} - reusing it.")
        return None

    print(f"Starting mock mail server on http://127.0.0.1:{port} ...")
    env = {**os.environ, "MCP_MAIL_PORT": str(port)}
    proc = subprocess.Popen(
        [sys.executable, str(MAIL_SERVER)], env=env, cwd=str(MAIL_SERVER.parent)
    )

    if not _wait_for_port(port):
        proc.terminate()
        sys.exit(
            f"Mail server did not come up on port {port} within "
            f"{STARTUP_TIMEOUT:.0f}s. Run it directly to see the error:\n"
            f"  uv run python {MAIL_SERVER.relative_to(ROOT)}"
        )

    print(f"Mail server up (pid {proc.pid}).")
    return proc


def main() -> int:
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("--sandbox", action="store_true",
                        help="run the LangSmith-sandboxed agent variant")
    parser.add_argument("--no-mail", action="store_true",
                        help="don't start the mock mail server")
    args, passthrough = parser.parse_known_args()

    if not (ROOT / ".env").exists():
        print("No .env found - copy .env.example to .env and add your API key.",
              file=sys.stderr)
        return 1

    # Imported after the .env check so the failure above is the clearer one.
    sys.path.insert(0, str(ROOT / "src"))
    from agent_core import settings

    db = ASSISTANT / "data" / "app.db"
    if not db.exists():
        print("Database not found - building it from seed.sql ...")
        subprocess.run([sys.executable, str(ROOT / "scripts" / "init_db.py")], check=True)

    mail_proc = None if args.no_mail else _start_mail_server(settings.MCP_MAIL_PORT)

    config = "langgraph_sandbox.json" if args.sandbox else "langgraph.json"
    if args.sandbox and not settings.LANGSMITH_ENABLED:
        print("Warning: --sandbox needs LANGSMITH_API_KEY in .env; runs will fail.",
              file=sys.stderr)

    cmd = ["langgraph", "dev", "--config", config,
           "--port", str(settings.LANGGRAPH_PORT), *passthrough]
    print(f"Starting: {' '.join(cmd)}\n")

    try:
        return subprocess.call(cmd, cwd=str(ASSISTANT))
    except FileNotFoundError:
        print("`langgraph` not found - run `uv sync` first, or use "
              "`uv run python scripts/dev.py`.", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 0
    finally:
        if mail_proc is not None:
            print("\nStopping mail server ...")
            mail_proc.terminate()
            try:
                mail_proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                mail_proc.kill()


if __name__ == "__main__":
    raise SystemExit(main())
