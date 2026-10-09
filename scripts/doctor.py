"""Check that this project is set up correctly, and say what to do if not.

Verifies the interpreter, the virtual environment, that declared dependencies
are actually importable, that .env covers the keys .env.example declares, and
that generated artifacts exist.

    uv run python scripts/doctor.py
"""

from __future__ import annotations

import importlib.metadata as md
import json
import os
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYPROJECT = ROOT / "pyproject.toml"
ENV_PATH = ROOT / ".env"
ENV_EXAMPLE = ROOT / ".env.example"
DB_PATH = ROOT / "sample" / "assistant" / "data" / "app.db"
KERNEL_DIR = Path(sys.prefix) / "share" / "jupyter" / "kernels" / "sayvero-async"
LAUNCHER = ROOT / "pw_kernel.py"

OK, WARN, FAIL = "ok", "warn", "fail"
ICONS = {OK: "[ok]  ", WARN: "[warn]", FAIL: "[FAIL]"}

# Keys that are genuinely optional — absent means a feature is off, not broken.
OPTIONAL_KEYS = {"TAVILY_API_KEY", "LANGSMITH_API_KEY", "LANGSMITH_ENDPOINT",
                 "ANTHROPIC_API_KEY", "OPENAI_API_KEY"}

# Distribution name -> module to import, where the two differ.
IMPORT_NAMES = {
    "python-dotenv": "dotenv",
    "tavily-python": "tavily",
    "langgraph-cli": "langgraph_cli",
    "langchain-mcp-adapters": "langchain_mcp_adapters",
    "langchain-quickjs": "langchain_quickjs",
    "deepagents-code": "deepagents_code",
}

results: list[tuple[str, str, str]] = []


def record(status: str, label: str, detail: str = "") -> None:
    results.append((status, label, detail))


def check_python() -> None:
    version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    # ruff: this deliberately checks a version the project doesn't support —
    # reporting that is the whole job of a setup doctor.
    if sys.version_info < (3, 11):  # noqa: UP036
        record(FAIL, f"Python {version}", "needs >=3.11 - run `uv sync`")
    elif sys.version_info >= (3, 15):
        record(FAIL, f"Python {version}", "needs <3.15")
    else:
        record(OK, f"Python {version}")

    in_venv = sys.base_prefix != sys.prefix
    expected = ROOT / ".venv"
    if not in_venv:
        record(WARN, "Virtual environment",
               "not active - prefix commands with `uv run`")
    elif Path(sys.prefix).resolve() != expected.resolve():
        record(WARN, "Virtual environment", f"active, but not {expected}")
    else:
        record(OK, "Virtual environment", str(expected))


def _declared_dependencies() -> list[str]:
    import tomllib  # 3.11+; imported here so check_python() can report old versions first

    with PYPROJECT.open("rb") as f:
        data = tomllib.load(f)
    deps = data.get("project", {}).get("dependencies", [])
    names = []
    for spec in deps:
        # Strip extras and version constraints: "langsmith[sandbox]>=1" -> langsmith
        name = spec.split(";")[0].split("[")[0]
        for sep in ("==", ">=", "<=", "~=", "!=", ">", "<"):
            name = name.split(sep)[0]
        names.append(name.strip())
    return names


def check_packages() -> None:
    missing, stale = [], []
    for name in _declared_dependencies():
        try:
            md.version(name)
        except md.PackageNotFoundError:
            missing.append(name)
            continue
        module = IMPORT_NAMES.get(name, name.replace("-", "_"))
        try:
            __import__(module)
        except Exception:
            stale.append(name)

    total = len(_declared_dependencies())
    if missing:
        record(FAIL, f"Dependencies ({total} declared)",
               f"not installed: {', '.join(sorted(missing))} - run `uv sync`")
    elif stale:
        record(WARN, f"Dependencies ({total} declared)",
               f"installed but won't import: {', '.join(sorted(stale))}")
    else:
        record(OK, f"Dependencies ({total} declared)", "all installed and importable")


def _parse_env(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        values[key.strip()] = value.strip().strip("'\"")
    return values


def check_env() -> None:
    if not ENV_PATH.exists():
        record(FAIL, ".env", "missing - copy .env.example to .env")
        return

    declared = _parse_env(ENV_EXAMPLE)
    actual = _parse_env(ENV_PATH)
    record(OK, ".env", str(ENV_PATH))

    missing = [k for k in declared if k not in actual and k not in OPTIONAL_KEYS]
    if missing:
        record(WARN, "Keys declared in .env.example",
               f"absent from .env: {', '.join(missing)}")

    # A placeholder value is the common failure: a key that looks set but isn't.
    placeholders = {
        k for k, v in actual.items()
        if v and k.endswith("_API_KEY") and (v.endswith("...") or v.startswith("your-"))
    }
    if placeholders:
        record(FAIL, "API keys",
               f"still placeholders: {', '.join(sorted(placeholders))}")

    # Treat a placeholder as absent for every check below.
    actual = {k: v for k, v in actual.items() if k not in placeholders}

    model = actual.get("MODEL", "openai:gpt-4.1")
    provider = model.split(":")[0]
    needed = {"openai": "OPENAI_API_KEY", "anthropic": "ANTHROPIC_API_KEY"}.get(provider)
    if needed and not (actual.get(needed) or os.environ.get(needed)):
        record(FAIL, f"MODEL={model}", f"needs {needed} in .env")
    elif needed:
        record(OK, f"MODEL={model}", f"{needed} is set")

    for key, feature in (("TAVILY_API_KEY", "web search"),
                         ("LANGSMITH_API_KEY", "tracing and the sandboxed agent")):
        if not actual.get(key):
            record(WARN, key, f"not set - {feature} disabled")
        else:
            record(OK, key, "set")


def check_artifacts() -> None:
    if not DB_PATH.exists():
        record(WARN, "Sample database",
               "not built - run `uv run python scripts/init_db.py`")
        return
    try:
        conn = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True)
        try:
            tables = conn.execute(
                "SELECT count(*) FROM sqlite_master WHERE type='table' "
                "AND name NOT LIKE 'sqlite_%'"
            ).fetchone()[0]
        finally:
            conn.close()
        record(OK, "Sample database", f"{tables} tables")
    except sqlite3.Error as exc:
        record(FAIL, "Sample database", f"unreadable: {exc}")


def check_notebooks() -> None:
    """The notebook toolchain, including what PyCharm needs but uv omits."""
    import importlib.util

    # `notebook` is required by PyCharm's Jupyter server (jupyterlab is not
    # enough) and `pip` by its package installer. A uv venv has neither
    # unless the dev group is synced.
    missing = [
        name for name in ("ipykernel", "notebook", "pip")
        if importlib.util.find_spec(name) is None
    ]
    if missing:
        record(FAIL, "Notebook toolchain",
               f"missing: {', '.join(missing)} - run `uv sync`")
    else:
        record(OK, "Notebook toolchain", "ipykernel, notebook, pip")

    spec = KERNEL_DIR / "kernel.json"
    if not spec.exists():
        record(WARN, "Jupyter kernel",
               "not registered - run `uv run python scripts/install_kernel.py`")
        return

    try:
        argv = json.loads(spec.read_text(encoding="utf-8")).get("argv", [])
    except (json.JSONDecodeError, OSError) as exc:
        record(FAIL, "Jupyter kernel", f"spec unreadable: {exc}")
        return

    # The whole point of the custom kernel is that it launches via pw_kernel.py.
    # A spec pointing anywhere else silently gives back a Selector loop.
    if not any(Path(arg).name == LAUNCHER.name for arg in argv):
        record(FAIL, "Jupyter kernel",
               "registered but not via pw_kernel.py - re-run install_kernel.py")
    elif not LAUNCHER.exists():
        record(FAIL, "Jupyter kernel", f"launcher missing: {LAUNCHER}")
    else:
        record(OK, "Jupyter kernel", "sayvero-async -> pw_kernel.py")


def main() -> int:
    print(f"\nsayvero setup check\n{'-' * 58}")

    check_python()
    check_packages()
    check_env()
    check_artifacts()
    check_notebooks()

    for status, label, detail in results:
        line = f"  {ICONS[status]} {label}"
        print(f"{line:<46} {detail}" if detail else line)

    failed = sum(1 for s, _, _ in results if s == FAIL)
    warned = sum(1 for s, _, _ in results if s == WARN)
    print(f"{'-' * 58}")
    if failed:
        print(f"{failed} problem(s) to fix, {warned} warning(s).\n")
        return 1
    print(f"Ready.{f' {warned} optional feature(s) disabled.' if warned else ''}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
