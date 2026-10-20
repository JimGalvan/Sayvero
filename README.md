# Sayvero

An American English coach for your real conversations. Sayvero listens to what
you say through your Bee wearable, catches the mistakes you keep repeating, and
shows them back to you as a short weekly list of patterns to practice.

## How it works

```
Bee wearable ──> bee proxy (Bee CLI) ──SSE──> FastAPI backend ──> Expo app
                                               │
                     filter agent ─> coach agent ─> organizer agent
                                               │
                                             SQLite
```

- The backend streams your live utterances from the Bee CLI proxy.
- A filter agent drops small talk and noise, and a coach agent flags clear
  learner mistakes with a natural alternative.
- An organizer agent groups those findings into recurring patterns, which the
  app shows by frequency or recency.

## Prerequisites

**Bee**

- A Bee device paired with the Bee app on your phone, with recording on
- The Bee account you use in that app (you'll log in to the CLI with it)

**Laptop** (Windows, macOS or Linux)

- [Node.js](https://nodejs.org/) 20 or newer
- Python 3.11 or newer and [uv](https://docs.astral.sh/uv/getting-started/installation/)
- An [OpenAI API key](https://platform.openai.com/api-keys)
- Chrome or Edge, to view the app in mobile mode

The laptop only needs internet access. Bee records on the device and the CLI
pulls your live transcript from Bee's servers, so the Bee doesn't have to be
near the laptop.

## Setup

Run each step in its own terminal from the project root.

**1. Connect the Bee CLI**

```bash
npm install -g @beeai/cli
bee login
bee ping
```

To check that your conversations are coming through, run
`bee stream --types new-utterance` and say something with the Bee on. Stop it
with `Ctrl+C`, then start the proxy and leave it running:

```bash
bee proxy --port 8787
```

**2. Start the backend**

```bash
uv sync
cp .env.example .env
```

Put your OpenAI key in `.env`, then:

```bash
uv run uvicorn sayvero.main:app --port 8000
```

Talk with the Bee on. The console shows each utterance, whether it was kept,
and any findings.

**3. Open the app**

```bash
cd mobile
npm install
cp .env.example .env
npx expo start --web --port 8081
```

The app opens at `http://localhost:8081`. For a phone-sized view, open the
browser's developer tools (`F12`), turn on the device toolbar
(`Ctrl+Shift+M`, or `Cmd+Shift+M` on a Mac), and pick a phone such as iPhone
14 Pro. Patterns appear after the organizer runs, about every 10 seconds; tap
refresh to load them.

## Trying it without a Bee

```bash
uv run python scripts/seed_patterns.py
```

This fills the database with sample patterns so you can look at the app
without recording anything.

## Configuration

`.env` holds two values:

| Variable | |
|---|---|
| `MODEL` | model for the agents, `openai:gpt-4.1` by default |
| `OPENAI_API_KEY` | your OpenAI key |

## Tests

```bash
uv run pytest
```

## License

[Apache 2.0](LICENSE)
