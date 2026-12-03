# Jevvy

> A friendly face for a decision model.

Paste something — an email, a review, a support ticket — ask a question in plain English, and get a straight answer with a confidence number. No JSON, no logits, no developer vocabulary on the page.

It's a small Python web app: one server file and one HTML page, no build step.

Underneath, it's [Jev](https://docs.typesafe.ai) (TypeSafe AI's System One): a decision model that answers structured questions about text. Jevvy is the human layer over it.

## What it does

Three kinds of question, all in normal language:

| You ask | You get |
|---|---|
| *"Is this email angry?"* | **Yes / No** with a % confidence |
| *"Which department should handle this?"* → list your options | The winning option 🏆 plus how every option scored |
| *"How urgent is this, from low to critical?"* | Where it landed 📊 with the odds for each level |

Beyond the happy path:

- Friendly, specific error messages for every failure mode — wrong key, out of credits, text too long, rate limited.
- The API key never reaches the browser: `server.py` holds it and forwards requests server-side.
- Nothing is stored. No database, no logs of your text.

## Run it

Two files matter: `server.py` (a zero-dependency helper) and `index.html` (the whole UI).

```bash
export TYPESAFE_API_KEY="your-key-here"   # get one at https://docs.typesafe.ai
python3 server.py
```

Then open **http://localhost:8710**.

No `pip install` — `server.py` uses only the standard library (`http.server`, `urllib`). It starts without a key, but the check happens per request: the first question comes back with a clear "No API key configured" message instead of a silent failure.

## How it works

```
Browser ──POST /ask──▶ server.py ──Bearer ${TYPESAFE_API_KEY}──▶ api.typesafe.ai/v1/systemone
        ◀── JSON ─────┘
```

TypeSafe's API doesn't allow direct browser calls (no CORS, and the key would be exposed), so the helper does exactly two jobs:

1. Serves `index.html` on port 8710.
2. Forwards each question to `https://api.typesafe.ai/v1/systemone` with your key attached.

Everything else — prompt construction, turning your three question types into the right request shape, and rendering scores back into human language — happens in the page.

## Configuration

| Variable | Default | What it does |
|---|---|---|
| `TYPESAFE_API_KEY` | `PASTE-YOUR-TYPESAFE-KEY-HERE` | Your own TypeSafe key, read from the environment. No key is committed to the repo. |
| `PORT` | `8710` | Port the helper listens on. |

`server.py` ships with the placeholder `PASTE-YOUR-TYPESAFE-KEY-HERE`; export your own key (or put it in a local `.env` you source) to replace it. Don't commit it — `server.log` and `__pycache__/` are already ignored, and the key should never enter the repo at all.

## Files

| File | What it is |
|---|---|
| `server.py` | Static server + authenticated forwarder, standard library only |
| `index.html` | The entire app — markup, styles, and the request/response logic |
| `HERE-NOW-README.md` | Notes for the hosted variant, if you deploy it |

## Deploying it somewhere

The helper is a single Python file with no dependencies, so any host that can run a tiny process works: a VPS, Fly.io, Railway, or a home machine behind a tunnel. Put it behind HTTPS and keep `TYPESAFE_API_KEY` in the host's secret store — never in the repo, and never in the page.

If you'd rather not run a server at all, TypeSafe keys can be proxied by a platform that injects the auth header server-side; that's what the sibling project [Jevocado](https://github.com/arjunatharvagupta-sys/jevocado) does with here.now.

## Why not run a model locally?

Open-source Jev-style models exist (e.g. **Laya**, Apache-2.0) and would remove the API key entirely — but they mean installing ML dependencies and downloading weights on every user's machine. For a tool this small, a free key and a single-file helper is the lighter path. The trade-off is named here so it's a decision, not an accident.

## License

Personal project. Jev / System One is a TypeSafe AI product; this repo is an independent client for it.
