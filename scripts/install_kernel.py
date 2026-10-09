"""Register the project's Jupyter kernel.

Points Jupyter at pw_kernel.py instead of the stock ipykernel launcher, so the
notebook keeps a ProactorEventLoop on Windows and `await` can spawn
subprocesses. Installs into the venv (sys.prefix), so it disappears with it.

    uv run python scripts/install_kernel.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "pw_kernel.py"

KERNEL_NAME = "sayvero-async"
DISPLAY_NAME = "sayvero (async)"

DEST = Path(sys.prefix) / "share" / "jupyter" / "kernels" / KERNEL_NAME


def main() -> int:
    if not LAUNCHER.exists():
        print(f"Launcher not found: {LAUNCHER}", file=sys.stderr)
        return 1

    spec = {
        "argv": [sys.executable, str(LAUNCHER), "-f", "{connection_file}"],
        "display_name": DISPLAY_NAME,
        "language": "python",
        "metadata": {"debugger": True},
    }

    DEST.mkdir(parents=True, exist_ok=True)
    (DEST / "kernel.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")

    print(f"Installed kernel '{KERNEL_NAME}' ({DISPLAY_NAME})")
    print(f"  spec:     {DEST / 'kernel.json'}")
    print(f"  launcher: {LAUNCHER}")
    print("\nStart JupyterLab with:  uv run jupyter lab")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
