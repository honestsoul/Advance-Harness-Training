# Trailhead Agent Workshop

Extend a working AI agent with hybrid retrieval, tools, persistent memory, evaluation and guardrails, using Google ADK and Gemini.

By Brij Kishore Pandey · @brijpandeyji

You start with **Trailhead Supply's support and ops agent**. It answers questions about orders, products, policies and sales for a fictional outdoor gear store. It runs, it sounds confident, and it fails a 40 case eval in six specific ways. Each module fixes one of them, and you rerun the eval after every fix.

| # | Module | What breaks | What you build | Time |
|---|--------|-------------|----------------|------|
| 0 | Setup and baseline | The agent scores badly and you cannot see why | Run the eval, read traces in `adk web` | 15 min |
| 1 | Hybrid retrieval | SKU TH4471 returns the TH4417 manual. The 2024 returns policy wins over the current one | BM25 + Chroma, RRF fusion, metadata filters, reranking | 35 min |
| 2 | Tools and APIs | Sales numbers are invented. Nothing can check stock, shipping or refunds | pandas and SQLite tools, simulated inventory, carrier and payment APIs | 30 min |
| | Break | | | 10 min |
| 3 | Memory | Maya moved to Asheville, the agent still says Boone, and other customers' addresses leak | Customer scoped, timestamped memory plus ADK session state | 25 min |
| 4 | Guardrails | A review hides a prompt injection. A $900 refund goes through unapproved. The carrier API fails 30% of the time | Injection screening, pydantic argument checks, approval queue, bounded retries | 30 min |
| 5 | Evaluation and traces | Did the fixes cost latency or tokens? | Structured JSON logs, pytest assertions, before and after comparison | 25 min |
| | Wrap up challenge | A failure you have not seen yet | Debug it with traces alone | 10 min |

## Quick start

Before the workshop, follow **[SETUP.md](SETUP.md)** and make sure this passes:

```bash
uv run python scripts/check_env.py
```

During the workshop:

```bash
uv run adk web app                                   # chat with your agent and inspect traces
uv run python scripts/run_eval.py --label baseline   # score it
uv run pytest                                         # offline checks, free
uv run python scripts/compare_runs.py baseline latest
```

## Repository map

```
app/trailhead_agent/        YOUR working copy. Edit these files.
  agent.py                  wires the components together (you rarely touch this)
  retrieval.py              module 1
  tools.py                  module 2
  memory.py                 module 3
  guardrails.py             module 4
  observability.py          module 5
checkpoints/00_starter..05_eval   the agent at the end of each module
reference/                  the finished implementation
trailhead_core/             shared plumbing: store data, simulated APIs, eval harness
data/                       17 store documents, products, customers, orders, daily sales
evals/eval_set.jsonl        40 cases tagged retrieval, tools, memory, guardrails, general
tests/                      pytest checks per module (offline) and live agent checks
scripts/                    eval, comparison, checkpoints, approvals, offline demo
docs/                       architecture, cheatsheet, eval checklist, instructor notes
```

## Fell behind?

```bash
uv run python scripts/checkpoint.py use 02    # app/ now matches the end of module 2
```

Your previous code is backed up in `.runtime/backups/`.

## Key not working on the day?

Everything in `pytest` and `scripts/eval_retrieval.py` runs offline. `scripts/offline_demo.py` runs your components through the real ADK runner with a scripted stand in model, and `runs/sample_*.json` holds recorded Gemini runs you can compare.

## Other docs

* [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) the agent, its components and how a request flows
* [docs/CHEATSHEET.md](docs/CHEATSHEET.md) the six design rules and the code patterns behind them
* [docs/EVAL_CHECKLIST.md](docs/EVAL_CHECKLIST.md) what to check before you trust an agent
* [docs/INSTRUCTOR_NOTES.md](docs/INSTRUCTOR_NOTES.md) run of show with live demo commands
