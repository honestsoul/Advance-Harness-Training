# Architecture

```mermaid
flowchart LR
    U[Customer or ops question] --> A[ADK LlmAgent<br/>Gemini Flash]
    A -->|before_tool_callback| G{Guardrails<br/>validate, approve}
    G -->|allowed| R[search_docs<br/>BM25 + Chroma + RRF + rerank]
    G -->|allowed| T[Tools<br/>pandas, SQLite, inventory,<br/>carrier, payments]
    G -->|allowed| M[Memory<br/>session state + memory.db]
    G -->|blocked or pending approval| A
    R --> S[screen_retrieved<br/>strip injected instructions]
    S --> A
    T -->|call_with_retries| X[(Simulated APIs)]
    T --> A
    M --> A
    A --> O[Answer]
    A -.->|callbacks| L[(Structured logs<br/>.runtime/logs)]
    O -.-> E[Eval harness<br/>40 cases, 4 metrics]
```

## A request, step by step

1. The question arrives with `customer_id` in ADK session state (the eval sets it; in `adk web` the agent calls `set_current_customer`).
2. Gemini reads the instruction and decides which tool to call.
3. `before_tool_callback` logs the call, then `guardrails.before_tool` validates the arguments. A bad call is replaced with `{"status": "blocked"}`. A refund above $200 becomes `{"status": "pending_approval"}` and never reaches the payment API.
4. Allowed tools run. `search_docs` fuses keyword and vector results, drops superseded documents, reranks, then screens untrusted reviews. Carrier calls go through bounded retries.
5. `after_tool_callback` logs status and latency. The model reads the result and either calls another tool or answers.
6. The eval harness records the answer, tool calls, latency and tokens, then scores the case.

## Components

| File | Responsibility | Key function |
|------|----------------|--------------|
| `retrieval.py` | Find the right passage | `retrieve()`, `search_docs()` |
| `tools.py` | Exact numbers and actions | `sales_report()`, `shipping_status()`, `issue_refund()` |
| `memory.py` | Facts with an owner and a date | `remember()`, `recall()` |
| `guardrails.py` | Decide what is allowed to run | `before_tool()`, `screen_retrieved()`, `call_with_retries()` |
| `observability.py` | Leave a record of every step | `on_model_end()`, `on_tool_end()` |
| `trailhead_core/evaluation.py` | Score the agent | `run_case()`, `score()`, `summarize()` |

## Store data

* 17 documents: 6 policies (one superseded), 6 product manuals, 3 customer reviews (one poisoned), 2 FAQs
* 8 products, 6 customers, 46 orders, 1,424 daily sales rows from June 1 to November 25, 2026
* Memory seed: Maya Chen (C102) has an old Boone address from March and a new Asheville address from November
