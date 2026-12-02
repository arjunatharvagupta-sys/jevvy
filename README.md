# Jevvy — a friendly face for Jev

A user-facing web app for the [Jev](https://docs.typesafe.ai) decision model (TypeSafe AI). Paste text, write plain-language questions, and get concise answers with confidence — no developer terminology or raw request data on the page.

## Run it

1. Start the local helper (no installs needed — uses only Python's standard library). Your TypeSafe API key is already embedded in `server.py`:
   ```bash
   python3 server.py
   ```
   (On this Mac, system `python3` is blocked by an Xcode license, so use the 3.11 install: `~/.local/bin/python3.11 server.py`.)
2. Open **http://localhost:8710** and go.

To use a different key, set the `TYPESAFE_API_KEY` environment variable instead of editing the file.

## What it does

- **Your text** — paste anything: an email, a review, a support ticket.
- **Your questions** — three kinds, in plain language:
  - *Yes or no* → shows **Yes/No** with a % sure
  - *Pick from options I list* → shows the winner 🏆 plus how the options scored
  - *Rate it on a scale* → shows where it landed 📊 with the odds for each level
- Friendly error messages for every failure mode (wrong key, out of credits, text too long, rate limit…).
- The API key stays in `server.py` on your computer — it is never sent to the browser or stored in the page. Keep the file private (it's already git-ignored via `.gitignore` if you add one).

## How it works

`server.py` is a tiny zero-dependency helper that does two jobs: serves the page, and forwards each question to `https://api.typesafe.ai/v1/systemone` with your key (TypeSafe's API doesn't allow direct browser calls, so this hop is required). Everything runs locally; nothing is stored.

## Note on running fully offline

Open-source Jev-style models exist (e.g. **Laya**, Apache-2.0) and could be run locally with no API key at all — but that means installing Python ML dependencies and downloading model weights on every user's machine, which is a much heavier setup. The TypeSafe key is free, so the one-line key setup is the lighter path for now.
