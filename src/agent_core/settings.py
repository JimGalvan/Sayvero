"""Settings, read once from the environment.

Every tunable the app has lives here rather than as a literal buried in a
module, so a deployment can be reconfigured without editing code. ``.env`` is
loaded from the project root, wherever this package happens to be imported
from.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# src/agent_core/settings.py -> src/agent_core -> src -> project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = PROJECT_ROOT / ".env"

load_dotenv(dotenv_path=ENV_PATH, override=True)


# --- Models ----------------------------------------------------------------
# Provider strings for langchain's init_chat_model, e.g. "openai:gpt-4.1".
MODEL = os.environ.get("MODEL") or "openai:gpt-4.1"
STRONG_MODEL = os.environ.get("STRONG_MODEL") or MODEL
