# Workshop Prerequisites: Reliable ADK Agents

By Brij Kishore Pandey · @brijpandeyji

Please finish these steps before class starts. They take about 10 minutes. If you only have 5 minutes, do steps 1 and 2 and use Codespaces.

## What you need

- A Google account, for a free Gemini API key
- A GitHub account, for Codespaces (recommended) or to clone the repo
- A Chrome or Edge browser
- Only if you run it on your own laptop: Python 3.11 to 3.13, Git and VS Code

## Step 1: Get your Gemini API key

1. Go to https://aistudio.google.com/apikey and sign in with your Google account.
2. Click **Create API key**.
3. Copy the key and keep it somewhere handy. You will paste it in step 3.

A free tier key works for the whole class. It has a per minute limit, so if you see a 429 error, wait a minute and try again.

## Step 2: Open the workshop repo

Repo: https://github.com/honestsoul/Advance-Harness-Training

**Option A: GitHub Codespaces (recommended, nothing to install)**

1. Sign in to GitHub. If you have no account, create a free one at https://github.com/signup
2. Open the repo link above.
3. Click the green **Code** button, then the **Codespaces** tab, then **Create codespace on main**.
4. Wait a few minutes while everything installs by itself. The free Codespaces allowance covers the workshop.

**Option B: Your own laptop**

Install Python 3.12, Git and VS Code first. Then run:

```bash
git clone https://github.com/honestsoul/Advance-Harness-Training.git
cd Advance-Harness-Training
pip install uv
uv sync
uv run python scripts/prepare.py
```

The last command downloads a small search model (about 80 MB). No key is needed for that part.

## Step 3: Add your key

In the terminal (Codespaces or your laptop), run:

```bash
cp .env.example .env
```

Open the new `.env` file and paste your key after `GOOGLE_API_KEY=` so the line reads `GOOGLE_API_KEY=your-key`. Save the file. Never share or commit this file.

## Step 4: Check that everything works

```bash
uv run python scripts/check_env.py
```

You should see **All set.** If any line shows `!!`, the fix is printed right under it.

## Step 5 (optional): Try the agent

```bash
uv run adk web app
```

Open the link it prints (Codespaces opens it for you). Pick `trailhead_agent` and ask: I'm customer C102. What's the status of order 5520?

## If something goes wrong

| Problem | Fix |
| --- | --- |
| 429 RESOURCE\_EXHAUSTED | Free tier limit. Wait a minute and try again. |
| 404 model not found | In `.env`, set `GEMINI_MODEL=gemini-3.5-flash` |
| Your company network blocks Codespaces | Use Option B on a personal laptop or network. |
| The search model download fails | Run `uv run python scripts/prepare.py` again on another network. |
| Still stuck | Join anyway. We set up together in the first 10 minutes of class. |
