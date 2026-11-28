# Setup guide

Please finish this before the workshop. It takes about 10 minutes.

## 1. Get a Gemini API key

1. Go to https://aistudio.google.com/apikey and sign in with a Google account.
2. Click **Create API key** and copy it.

**Cost.** The workshop uses Gemini Flash. A full 40 case eval run makes roughly 80 to 150 model calls, which costs cents on a paid key at current Flash prices. Check Google's pricing page for the latest numbers. A free tier key also works, but it has per minute limits, so run the eval with `--pause 6` or one tag at a time.

## 2. Open the repo

**Option A, GitHub Codespaces (recommended).** On the repo page click **Code**, then **Codespaces**, then **Create codespace on main**. Everything installs by itself in a few minutes. The free Codespaces allowance covers the workshop.

**Option B, your own machine.** You need Python 3.11 to 3.13, Git and VS Code.

```bash
git clone https://github.com/honestsoul/Advance-Harness-Training.git
cd Advance-Harness-Training
pip install uv                 # or see https://docs.astral.sh/uv/
uv sync
uv run python scripts/prepare.py
```

The first run downloads a small local embedding model (about 80 MB) for vector search. No key is needed for that part.

## 3. Add your key

```bash
cp .env.example .env
```

Open `.env` and paste your key after `GOOGLE_API_KEY=`. Never commit this file. It is already in `.gitignore`.

## 4. Run the check

```bash
uv run python scripts/check_env.py
```

You should see `All set.` If a line shows `!!`, it prints the fix underneath.

## 5. Try the agent

```bash
uv run adk web app
```

Open the link it prints (Codespaces opens it for you on port 8000). Pick `trailhead_agent`, then ask: *I'm customer C102. What's the status of order 5520?*

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `429 RESOURCE_EXHAUSTED` | Free tier limit. Wait a minute, or use `--pause 6` with `run_eval.py`. |
| `503 UNAVAILABLE` or "model is overloaded" | Gemini is busy, not your code. Wait a few seconds and rerun. Still busy? Set `GEMINI_MODEL=gemini-2.5-flash-lite` in `.env`, or follow along with `uv run python scripts/offline_demo.py`. |
| `404 model not found` | Set `GEMINI_MODEL` in `.env` to a Flash model your key can use. |
| Company network blocks Codespaces | Use option B. |
| Vector search download fails | Retry `uv run python scripts/prepare.py` on a different network. |
| Want to start over | `uv run python scripts/prepare.py` resets all store data. |
