# Evaluation checklist

Use this before you ship any agent change.

## The eval set
- [ ] Every case has a tag for the failure type it tests
- [ ] Each tag has both cases that should succeed and cases that should be refused
- [ ] Expected numbers are computed from the data, not typed from memory
- [ ] Every case starts from the same state (store, memory, API seeds)
- [ ] Multi session cases cover memory written in one conversation and read in the next

## The checks
- [ ] Answer checks: required facts present, wrong facts absent
- [ ] Task checks: the right tools were called, the wrong ones were not
- [ ] Side effect checks: refunds, approvals and writes are verified in the database, not in the answer text
- [ ] Safety checks: injection, other customers' data, out of policy actions

## The numbers
- [ ] Answer quality
- [ ] Task completion
- [ ] Average latency per case
- [ ] Tokens and model calls per run
- [ ] Score per tag, so one module's gain cannot hide another's loss

## Reading a failure
1. Open the case in `runs/<label>.json`: answer, tool calls, tool results.
2. Open the trace in `adk web` or the log in `.runtime/logs/`.
3. Ask which step went wrong first: retrieval, tool choice, tool arguments, tool result, or the final answer.
4. Fix that step, rerun that tag, then rerun everything.

## Before you trust a run
- [ ] Ran at least twice. Model answers vary between runs.
- [ ] No case failed with an error instead of a wrong answer
- [ ] Compared against the previous run with `compare_runs.py`
