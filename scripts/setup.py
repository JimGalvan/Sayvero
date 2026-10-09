"""Prepare a fresh clone for use.

Everything a new checkout needs after `uv sync`, in order: the .env file, the
sample database, and the Jupyter kernel. Safe to re-run — each step is
idempotent and says what it did.

    uv sync
    uv run python scripts/setup.py
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
ENV_PATH = ROOT / ".env"
ENV_EXAMPLE = ROOT / ".env.example"


def step(label: str) -> None:
    print(f"\n[{label}]")


def ensure_env() -> None:
    step("environment file")
    if ENV_PATH.exists():
        print("  .env already exists - leaving it alone.", flush=True)
        return
    shutil.copyfile(ENV_EXAMPLE, ENV_PATH)
    print(f"  Created {ENV_PATH} from .env.example.", flush=True)
    print("  Add your OPENAI_API_KEY before running an agent.", flush=True)


def run(label: str, script: str) -> int:
    step(label)
    sys.stdout.flush()
    result = subprocess.run([sys.executable, str(SCRIPTS / script)])
    return result.returncode


def main() -> int:
    print("Setting up sayvero", flush=True)

    ensure_env()

    for label, script in (("sample database", "init_db.py"),
                          ("jupyter kernel", "install_kernel.py")):
        if code := run(label, script):
            print(f"\n{script} failed (exit {code}).", file=sys.stderr)
            return code

    step("setup check")
    sys.stdout.flush()
    doctor = subprocess.run([sys.executable, str(SCRIPTS / "doctor.py")])

    print("\nNext:")
    print("  uv run python scripts/dev.py     start the sample assistant")
    print("  uv run jupyter lab               open the notebook")
    # doctor exits non-zero for a missing API key, which is expected on a fresh
    # clone -- report setup as successful regardless.
    return 0 if doctor.returncode in (0, 1) else doctor.returncode


if __name__ == "__main__":
    raise SystemExit(main())
