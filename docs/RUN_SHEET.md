# Run sheet

One page to keep beside you. Times are elapsed from the start. Slide numbers match the main deck. "Map" means switch to the level map tab and click that level. Prefix every command with `uv run`.

**Before 0:00:** `python scripts/prepare.py`. Open three tabs: the deck (`docs/deck.html` opened from your computer, press F for full screen), `adk web app`, the level map. Terminal open in VS Code. Level map link ready to paste.

| Time | Slides | You click or run | Map | Attendees do |
|---|---|---|---|---|
| 0:00 | 1 Cover | Ask the room to open the repo in Codespaces | | Start the Codespace |
| 0:01 | 2 Your guide | About a minute on you | | |
| 0:02 | 3 Map of the day | Click through the level map once | Show it, paste the link | Open the level map |
| 0:03 | 4 Tools | 5 clicks, one per tool | | |
| 0:04 | 5 to 9 Key terms | 4 clicks per slide, keep it brisk | | |
| 0:07 | 10 to 21 Basics | Car 6 clicks, rings 5 clicks, refund plays by itself | | |
| 0:11 | 22 Run of show | One look, then into level 1 | | |
| 0:12 | 23 Level 1 | `python scripts/plain_call.py`, then adk web, plain_llm, ask the returns question | Level 1 | Watch |
| 0:17 | 24 Your turn, 5 min | Paste the level map link | Link | `python scripts/plain_call.py` with two questions, then `python scripts/run_eval.py --label baseline --pause 2`, post the score |
| 0:25 | 25 to 26 Level 2 | adk web, trailhead_agent, sleeve question, open the trace: search_docs is empty | Level 2 | Watch |
| 0:33 | 27 Your turn, 8 min | Type the two lines of `retrieve()`, paste the link | Link | Write `retrieve()`, then `pytest tests/test_rag.py` and `python scripts/eval_retrieval.py` (0/12 to 9/12) |
| 0:45 | 28 to 31 Level 3 | Ask the returns question live, show the source of each hit | Level 3 | Watch |
| 0:55 | 32 Your turn, 10 min | Type `bm25_search` and `rrf_fuse`, paste the link | Link | Finish `passes_filters` and the SKU boost, then `eval_retrieval.py` (11/12) and `pytest tests/test_retrieval.py` |
| 1:10 | 33 to 36 Level 4 | Three attacks: C103 Trailrunner reviews, $900 refund on order 5547, order 5512 | Level 4 | Watch |
| 1:20 | 37 Your turn, 10 min | Type `before_tool`, paste the link | Link | Finish `_check_refund`, `screen_retrieved`, `call_with_retries`, then `pytest tests/test_guardrails.py`. Rerun the refund, `python scripts/approve.py` |
| 1:35 | 38 Break | Leave the scoreboard up | | Behind? `python scripts/checkpoint.py use L4` |
| 1:45 | 39 to 42 Level 5 | Ask October tent revenue live | Level 5 | Watch |
| 1:53 | 43 Your turn, 8 min | Type `sales_report`, paste the link | Link | Finish `check_inventory` and the instruction lines, then `pytest tests/test_tools.py`. Expect $212,360 |
| 2:05 | 44 to 47 Level 6 | Ask the C102 address question live | Level 6 | Watch |
| 2:13 | 48 Your turn, 8 min | Type the customer scope, paste the link | Link | Newest value per key, owner and timestamp, then `pytest tests/test_memory.py`. Expect Asheville |
| 2:25 | 49 to 52 Level 7 | Ask the room what they log today | Level 7 | Watch |
| 2:35 | 53 Your turn, 8 min | Type `on_tool_end`, paste the link | Link | Finish `on_model_end`, then `python scripts/run_eval.py --label final --pause 2` and `python scripts/compare_runs.py baseline final` |
| 2:50 | 54 Challenge, 10 min | Introduce one challenge live | | Pick one, debug with traces and logs only |
| 3:00 | 55 to 56 Rules, next | Share the repo link, take questions | | |

**Behind at any level:** `python scripts/checkpoint.py use L2` (L2 to L7) puts `app/` at the end of that level.

**If Gemini returns 503 or 429 (slide 57):**
1. Wait a few seconds and run it again. `run_eval.py` retries busy errors on its own.
2. Set `GEMINI_MODEL=gemini-2.5-flash-lite` in `.env` and rerun.
3. Show the flow with no key: `python scripts/offline_demo.py`.
4. Keep going: `pytest` and `scripts/eval_retrieval.py` never call Gemini.

**Level map link:** the hosted copy, once shared, or `docs/levels.html` in the repo. In a Codespace, `python -m http.server 8000 -d docs` and open the forwarded port, then `/levels.html`.
