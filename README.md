# Sayvero

An American English coach for your real conversations. Sayvero listens to what
you say through your Bee wearable, catches the mistakes you keep repeating, and
shows them back to you as a short weekly list of patterns to practice.

Language apps teach you from scripted lessons. Sayvero starts from how you
actually talk at work, at home, and with friends, so what you practice is
what you really get wrong.

## How it works

```
Bee wearable ──> bee proxy (Bee CLI) ──SSE──> FastAPI backend ──> Expo app
                                               │
                     filter agent ─> coach agent ─> organizer agent
                                               │
                                             SQLite
```

1. **Live transcript.** The backend subscribes to `new-utterance` events from
   the Bee CLI's local proxy (`/v1/stream`) while you talk.
2. **Filter agent.** Drops chunks with nothing to analyze, like
   "okay", filler, or transcription noise.
3. **Coach agent.** Reads each kept utterance as spoken English, not written
   text, and returns only clear, high-confidence learner mistakes, each with a
   natural alternative and a rewrite of the whole sentence.
4. **Organizer agent.** Every 10 seconds it groups new findings into patterns,
   so "make groceries", "made groceries" and "making groceries" all count
   toward one habit: *make groceries → go grocery shopping*.
5. **App.** The Expo app lists this week's patterns, sorted by how often they
   happen or how recently, each with the last real sentence you said and how a
   native speaker would say it.

The agent code is in [src/agents](src/agents), the pipeline in
[src/sayvero/utterance_pipeline.py](src/sayvero/utterance_pipeline.py), and the
app in [mobile](mobile).

## Requirements

- A Bee device paired to your account
- Python 3.11+ and [uv](https://docs.astral.sh/uv/)
- Node.js 20+
- An OpenAI API key (or any provider LangChain's `init_chat_model` supports)

## Run it

**1. Bee CLI**

```bash
npm install -g @beeai/cli
bee login
bee proxy --port 8787
```

Leave the proxy running. The backend reads the live stream from
`http://127.0.0.1:8787/v1/stream`.

**2. Backend**

```bash
uv sync
uv run python scripts/setup.py
```

This creates `.env` from `.env.example`. Add your `OPENAI_API_KEY` to it, then:

```bash
uv run uvicorn sayvero.main:app --port 8000
```

The backend starts listening to Bee straight away. Talk with the Bee on and
you'll see each utterance, the filter decision, and any findings in the
console.

**3. App**

```bash
cd mobile
npm install
cp .env.example .env
npx expo start
```

Press `w` for the web preview, or scan the QR code with Expo Go. On a phone,
set `EXPO_PUBLIC_API_URL` in `mobile/.env` to your computer's LAN address (for
example `http://192.168.1.20:8000`) and start the backend with
`--host 0.0.0.0`.

The backend also serves a simple web version of the same screen at
`http://localhost:8000/patterns`.

## Trying it without a Bee

`uv run python scripts/seed_patterns.py` fills the database with sample
patterns so you can look at the app without recording anything.

## Configuration

All in `.env`.

| Variable | |
|---|---|
| `MODEL` | model for the agents, e.g. `openai:gpt-4.1` |
| `STRONG_MODEL` | defaults to `MODEL` |
| `OPENAI_API_KEY` | required for the default provider |
| `LANGSMITH_API_KEY` | optional, for tracing |

Switching provider is an env change: `MODEL=anthropic:claude-sonnet-4-6` with
`ANTHROPIC_API_KEY` set.

## Tests

```bash
uv run pytest
```

`uv run python scripts/doctor.py` checks your setup if something doesn't start.

## License

[Apache 2.0](LICENSE)
