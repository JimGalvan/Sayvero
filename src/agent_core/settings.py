import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = PROJECT_ROOT / ".env"
DEFAULT_MODEL = "openai:gpt-4.1"

load_dotenv(dotenv_path=ENV_PATH, override=True)

MODEL = os.environ.get("MODEL") or DEFAULT_MODEL
