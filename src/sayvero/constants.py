import string
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
DATABASE_URL = f"sqlite+aiosqlite:///{(DATA_DIR / 'app.db').as_posix()}"
TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"
API_V1_PREFIX = "/api/v1"
PATTERNS_API_PREFIX = f"{API_V1_PREFIX}/patterns"
CORS_ALLOWED_ORIGINS = ["http://localhost:8081"]
ID_LENGTH = 12
ID_ALPHABET = string.ascii_letters + string.digits
CATEGORY_MAX_LENGTH = 100
IMPORTANCE_MAX_LENGTH = 10
BEE_STREAM_URL = "http://127.0.0.1:8787/v1/stream"
BEE_CONNECT_TIMEOUT_SECONDS = 10.0
NEW_UTTERANCE_EVENT = "new-utterance"
QUEUE_MAX_SIZE = 100
MAX_SEEN_UTTERANCES = 100
KEEP_DECISION = "KEEP"
FINDING_ORGANIZER_INTERVAL_SECONDS = 10
MOCK_INTERVAL_SECONDS = 2.0
MOCK_UTTERANCES = [
    "Yesterday I go to the store to buy some milk.",
    "She don't like drinking coffee in the morning.",
    "Can you explain me how this works?",
    "I had a great conversation with my friend yesterday.",
    "Okay.",
]
