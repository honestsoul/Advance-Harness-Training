# Trailhead Agent Workshop

Extend a working AI agent with hybrid retrieval, tools, persistent memory, evaluation and guardrails, using Google ADK and Gemini.

By Brij Kishore Pandey · @brijpandeyji

You build **Trailhead Supply's support and ops agent** one level at a time, for a fictional outdoor gear store. Level 1 is a plain Gemini call, something everyone has done. Each level after that adds one piece, explains the idea when it first appears, and ends with a check that tells you whether you passed. Do the exercises by hand or with your AI coding assistant: the check works either way.

| Level | You add | What it fixes | How you know you passed | Time |
|---|---------|---------------|-------------------------|------|
| 1 | A plain LLM call | Nothing yet. Gemini guesses because it has never seen the store's documents | `scripts/plain_call.py` answers, and your baseline eval is saved | 13 min |
| 2 | RAG with vector search | The search tool returns nothing, so the agent still guesses | `pytest tests/test_rag.py`, and `eval_retrieval.py` hit@1 goes from 0/12 to 9/12 | 20 min |
| 3 | Hybrid retrieval | SKU TH4471 returns the TH4417 manual. The 2024 returns policy can beat the current one | `pytest tests/test_retrieval.py`, and hit@1 reaches 11/12 | 25 min |
| 4 | Guardrails | A review hides a prompt injection. A $900 refund goes through unapproved. The carrier API fails 30% of the time | `pytest tests/test_guardrails.py` | 25 min |
| | Break | | | 10 min |
| 5 | Tools | The agent has no sales or stock tools, so it cannot give real numbers | `pytest tests/test_tools.py` | 20 min |
| 6 | Memory | Maya moved to Asheville, the agent still says Boone, and other customers' addresses leak | `pytest tests/test_memory.py` | 20 min |
| 7 | Evaluation and traces | Did the fixes cost latency or tokens? | Your final eval beats the baseline, and every case has a log line | 25 min |
| | Wrap up challenge | A failure you have not seen yet | Debug it with traces alone | 10 min |

A clickable level map with the picture, the code, the exercise and the check for every level is in [docs/levels.html](docs/levels.html).

## Quick start

Before the workshop, follow **[SETUP.md](SETUP.md)** and make sure this passes:

```bash
uv run python scripts/check_env.py
```

During the workshop:

```bash
uv run python scripts/plain_call.py                  # level 1: one plain Gemini call
uv run adk web app                                   # chat with plain_llm or trailhead_agent, inspect traces
uv run python scripts/run_eval.py --label baseline   # score it
uv run pytest                                         # offline checks, free
uv run python scripts/compare_runs.py baseline latest
```

## Repository map

```
app/plain_llm/              level 1: a plain Gemini agent with no tools
app/trailhead_agent/        YOUR working copy. Edit these files.
  agent.py                  wires the components together (you rarely touch this)
  retrieval.py              levels 2 and 3
  guardrails.py             level 4
  tools.py                  level 5
  memory.py                 level 6
  observability.py          level 7
checkpoints/L1_plain..L7_evals   the agent at the end of each level
reference/                  the finished implementation
trailhead_core/             shared plumbing: store data, simulated APIs, eval harness
data/                       17 store documents, products, customers, orders, daily sales
evals/eval_set.jsonl        40 cases tagged retrieval, tools, memory, guardrails, general
tests/                      pytest checks per level (offline) and live agent checks
scripts/                    plain call, eval, comparison, checkpoints, approvals, offline demo
docs/                       level map, architecture, cheatsheet, eval checklist, instructor notes
maintainer/                 rebuilds the checkpoints from the reference (instructors only)
```

## Fell behind?

```bash
uv run python scripts/checkpoint.py use L3    # app/ now matches the end of level 3 (or just: use 3)
```

Your previous code is backed up in `.runtime/backups/`.

## Key not working on the day?

Everything in `pytest` and `scripts/eval_retrieval.py` runs offline. `scripts/offline_demo.py` runs your components through the real ADK runner with a scripted stand in model, and `runs/sample_*.json` holds recorded Gemini runs you can compare.

## Other docs

* [docs/levels.html](docs/levels.html) the clickable level map
* [docs/deck.html](docs/deck.html) the workshop slides as one file: download it, open it in Chrome, press F for full screen
* [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) the agent, its components and how a request flows
* [docs/CHEATSHEET.md](docs/CHEATSHEET.md) one design rule per level and the code behind it
* [docs/EVAL_CHECKLIST.md](docs/EVAL_CHECKLIST.md) what to check before you trust an agent
* [docs/INSTRUCTOR_NOTES.md](docs/INSTRUCTOR_NOTES.md) run of show with live demo commands
* [docs/RUN_SHEET.md](docs/RUN_SHEET.md) one page run sheet: minute, slide, command, level map and attendee steps
