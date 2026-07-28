# My CEO

**An agentic AI system that runs the complete order-to-delivery lifecycle of a real clothing manufacturing business, autonomously, so the owner doesn't have to manage it manually.**

## Why this project

Small and mid-size garment manufacturers in India typically run their entire operation — order intake, inventory, procurement, production tracking, quality control, shipping, finance — through a mix of memory, WhatsApp messages, paper registers, and Excel sheets. The owner is the single point of failure: if they're unavailable, unreachable, or simply stretched too thin, decisions stall. Nothing is centralized, nothing talks to anything else, and there's no way to ask "how is the business doing right now" without manually checking five different places.

**My CEO exists to answer one question: what would it take to let an AI system run this business's day-to-day operations well enough that the owner only needs to step in for the decisions that actually require a human — approving a shipment, approving a purchase, resolving an edge case?**

This is not a toy chatbot demo. It's a genuine attempt to design and build a multi-agent system the way a real engineering team would approach automating a real, messy, physical-world business — complete with the hierarchy, escalation logic, and judgment calls that a human management structure would have.

## The problem, concretely

- Orders come in from multiple channels (WhatsApp, walk-in, distributors) with no single record
- Nobody tracks, in real time, whether raw material stock can actually fulfill an order until someone manually checks
- Purchase decisions (which supplier, at what price) depend on one person's memory of past supplier performance
- Quality control happens (if at all) only at the very end, after an entire batch is already sewn — meaning defects discovered late can ruin dozens of pieces instead of being caught early
- Shipping costs are compared manually, if compared at all
- The owner has no aggregated, reasoned-over view of "what's actually happening across the business today" — only scattered raw data

**My CEO's job is to solve each of these with a dedicated agent, coordinated through a management hierarchy that mirrors how a well-run factory floor is actually organized.**

## What makes this different from a simple RAG/chatbot project

| Typical portfolio AI project | My CEO |
|---|---|
| One LLM call answers one question | 40+ coordinated agents, each with a narrow job |
| Flat structure — user asks, bot answers | Real hierarchy: Workers → Supervisors → Department Heads → Unit Orchestrators → Master Orchestrator |
| LLM used for everything | LLM used **only** where genuine judgment/ambiguity exists; deterministic code everywhere else |
| No persistent memory beyond one chat | Long-term pattern memory in Pinecone; permanent audit trail in Postgres |
| No real business logic | Real inventory math, real supplier tradeoffs, real quality thresholds, real shipping cost comparisons |

## Architecture — the hierarchy explained

The system is organized exactly like a company org chart — because that's genuinely the right mental model for coordinating many narrow-purpose agents without chaos.

```
Master Orchestrator (CEO)                                    <- top-level, built last
    |
    +-- Critic Agent (peer-level, independent auditor)        <- cuts across everything
    |
    +-- Unit 1 - Operations Core
    |       +-- Dept A - Finance (1 head + 5 workers)
    |       +-- Dept B - OPS [COMPLETE] (1 head + 3 supervisors + 7 workers)
    |       +-- Dept C - Procurement (1 head + 1 supervisor + 4 workers)
    |
    +-- Unit 2 - Intelligence & Output
    |       +-- Dept D - Intelligence (1 head + 4 workers)
    |       +-- Dept E - Report (1 head + 1 worker)
    |
    +-- Unit 3 - Support & Interface
    |       +-- Dept F - Communications (1 head + 2 workers)
    |       +-- Dept G - Chatbot (routes to everything else)
    |
    +-- Unit 4 - Edge Case Handler (standalone)
```

**Total: 40 named nodes** across the full design. Not all are built yet — see Build Status below.

### What "parent -> child" actually means here — the reporting pattern

This same relationship repeats at every level, and it's the core design principle of the whole system:

```
Worker Agent
  -> does ONE narrow job (check stock, count rejects, fetch shipping rates)
  -> stays deterministic (plain Python) UNLESS genuine ambiguity requires 
     LLM judgment (e.g., matching "Cotton" to "Cotton Fabric - White" in 
     inventory - a real fuzzy-matching problem, not something a fixed 
     rule can solve)
  -> passes its raw findings up to its Supervisor - never talks to 
     anyone above the Supervisor directly

Supervisor
  -> oversees ONLY its own workers, nobody else's
  -> ALWAYS uses LLM reasoning - its job is judgment: verifying workers' 
     output makes sense, correlating signals across workers (e.g., "2 
     employees absent AND utility usage lower than average - that's 
     internally consistent, not an anomaly"), producing suggestions
  -> can RE-CALL any of its workers for a fresher run if its reasoning 
     decides it needs one
  -> writes a small, TEMPORARY report (logged, not permanently archived)
  -> passes this report up to its Department Head - never further up 
     than that

Department Head
  -> oversees the WHOLE department (all its Supervisors)
  -> ALWAYS uses LLM reasoning - queries Pinecone for similar historical 
     patterns before deciding anything
  -> can RE-CALL any Supervisor for a fresher picture
  -> decides on cross-supervisor coordination (e.g., "Quality Supervisor 
     confirmed QA passed - now tell Supply Chain Supervisor to run the 
     Shipping Agent")
  -> produces ONE accumulated report, saved PERMANENTLY (unlike a 
     Supervisor's temporary report) and embedded into Pinecone as 
     long-term memory for future reasoning
  -> passes this up to its Unit Orchestrator

Unit Orchestrator / Master Orchestrator
  -> same pattern, one level higher - coordinates Department Heads (or 
     Unit Orchestrators, for the Master), escalates to the human owner 
     only when a decision genuinely needs one
```

**Why this matters**: no agent ever skips a level. A worker never reports directly to a Department Head; a Supervisor never reports directly to the Master Orchestrator. This isn't bureaucracy for its own sake — it means each layer only has to reason about the layer directly below it, which keeps every individual agent's job small, testable, and debuggable in isolation.

### Why LLM reasoning isn't used everywhere

A deliberate design choice, not a limitation: **LLM calls cost money and introduce non-determinism — they should only be used where a genuine judgment call exists.** Concretely:

- **Purchase Order Agent, QA Counter Agent, Shipping Agent (rate fetching)** -> pure Python. Counting, comparing numbers, calling an API — no ambiguity to resolve.
- **Inventory Tracker Agent** -> LLM used, because matching an order's fabric description to the right inventory item by name is a genuine fuzzy-matching problem.
- **Every Supervisor and Department Head** -> LLM used, always, because their entire job is judgment: is this pattern normal, does this warrant escalation, what should happen next.

This is the kind of architectural reasoning a real engineering team applies when they're not just chasing "use AI everywhere" — and it's demonstrated concretely across this codebase, not just claimed.

## Tech Stack

| Layer | Technology | Why |
|---|---|---|
| Agent framework | **LangGraph** (StateGraph, conditional edges, `PostgresSaver` checkpointing) | Chosen over CrewAI/AutoGen for consistency across the whole system, and because of existing production LangGraph experience from a prior project — mixing 3 frameworks across one system adds real integration cost for no clear benefit |
| LLM | Claude Haiku (`claude-haiku-4-5-20251001`) | Cost-efficient for a system making many small, frequent reasoning calls |
| Database | PostgreSQL via [Neon](https://neon.tech) (serverless, free tier) | Genuinely free indefinitely (not a 12-month trial); fully Postgres-compatible |
| Vector store | Pinecone (6 namespaces, 3,720 chunks, 25 sources) | Powers both a general business knowledge base and Department Heads' long-term pattern memory |
| Human input | Google Sheets (GCP API/`gspread`) *and* Streamlit, dual-path by design | Demonstrates two distinct real-world integration patterns on the same data (external tool integration vs. first-party UI) |
| Observability | LangSmith | LLM-specific tracing — see every node's reasoning, tool calls, latency |
| Evaluation | RAGAS | Retrieval quality measurement for the Pinecone knowledge base |
| Embeddings | Sentence Transformers (`all-MiniLM-L6-v2`) | Free, local, no per-call cost |
| CI | GitHub Actions | Lints + tests all deterministic logic (routing functions, tool functions) on every push |
| Deployment (planned) | Docker, Azure VM | Azure chosen deliberately over more AWS EC2 to build genuine multi-cloud experience |

## Build Status

### OPS Department — fully built (1 head, 3 supervisors, 7 workers = 11 agents)

**Daily Tracking Supervisor** (oversees 2 workers)
- Utility Tracker Agent — reads today's utility reading, flags missing data
- Attendance & Production Agent — reads all active employees' attendance, tags pieces completed to a specific order
- Supervisor cross-correlates the two (e.g., absences vs. utility usage) — tested end-to-end

**Supply Chain Supervisor** (oversees 3 workers)
- Inventory Tracker Agent — LLM-matches fabric/accessory needs to inventory, using Pinecone-retrieved industry consumption guidance
- Purchase Order Agent — mechanical, only creates a draft PO when a real stock gap is confirmed
- Shipping Agent — fetches live Shiprocket courier rates, compares minimum 3, **never auto-books** (booking is intentionally left unimplemented pending an explicit owner-approval flow — a deliberate safety choice, not an oversight)
- Supervisor independently verifies each of the three (they don't naturally correlate with each other, unlike the Daily Tracking pair)

**Quality Supervisor** (oversees 2 workers)
- QA Counter Agent — pure numeric rejection-rate counting, no LLM
- QA Analyst Agent — LLM reasoning over defect trends, produces the final "ready to ship" signal
- Supervisor verifies consistency between the two, issues the final quality verdict

**OPS Department Head**
- Coordinates all 3 Supervisors' reports (order-scoped)
- Queries Pinecone for historical patterns before reasoning
- Decides when a Supervisor needs re-calling (e.g., rework consuming material → re-check inventory) and when an order is genuinely ready for dispatch
- Saves an accumulated report permanently; embeds it into Pinecone

### Not yet built
Finance Department, Procurement Department, Intelligence Department, Report Department, Communications Department, Chatbot, Critic Agent, Edge Case Handler, 3 Unit Orchestrators, Master Orchestrator

## Database

~27 PostgreSQL tables covering master data (customers, suppliers, products, employees), orders and every satellite table (sizes, garment spec, accessories, pricing, payments), inventory/procurement, production/QC, daily operational feeds, and system/reference tables. Full DDL in `input_database/schema.sql`.

Notable schema decisions:
- Cost and working-hour columns are computed automatically via Postgres `GENERATED ALWAYS AS` columns — no application-side math
- `daily_attendance.order_id` links daily piece-counts to a specific order, so production-completion detection needs zero hardcoded calculation — raw facts flow to the Supervisor's LLM, which reasons about progress
- `rates` table supports historical rate changes via `effective_from`/`effective_to`, so past cost calculations stay accurate even after rates change

## Project Structure

```
my-ceo-plus-chatbot/
├── .github/workflows/ci.yml
├── requirements.txt / conftest.py
├── tests/
├── input_database/          (schema, seed scripts, Pinecone ingestion)
├── streamlit_app/            (order, attendance, utility intake forms)
└── agents/
    ├── tools/                 (postgres_tools, sheets_tools, pinecone_tools, shipping_tools)
    └── unit1_operations_core/ops/
        (Daily Tracking, Supply Chain, and Quality groups + OPS Department Head)
```

## Setup

1. Clone the repo, create/activate a Python 3.11 virtual environment
2. `pip install -r requirements.txt`
3. Create `.env` with `NEON_DB_URL`, `ANTHROPIC_API_KEY`, `PINECONE_API_KEY`, `SHIPROCKET_EMAIL`, `SHIPROCKET_PASSWORD`, `FACTORY_PINCODE`
4. Place your GCP service account key at `input_database/gcp_service_account_key.json`
5. `python input_database/create_tables.py` → `seed_master_data.py` → `seed_monthly_data.py`
6. `python input_database/knowledge_sources/ingest_to_pinecone.py`

## Roadmap

- [x] Architecture & hierarchy design
- [x] PostgreSQL schema & deployment (Neon)
- [x] Google Sheets + Streamlit dual input paths
- [x] Pinecone knowledge base (3,720 chunks, 6 namespaces)
- [x] **OPS Department — fully built as LangGraph StateGraphs**
- [x] CI (GitHub Actions)
- [ ] Finance, Procurement, Intelligence, Report, Communications Departments
- [ ] Chatbot, Critic Agent, Edge Case Handler
- [ ] Master Orchestrator & Unit Orchestrators
- [ ] End-to-end testing
- [ ] Azure deployment

## Related Projects
- [RAG-Humanitarian-Risk-Analysis-India](https://github.com/Ifsaurabh/RAG-Humanitarian-risk-analysis-india)
- [LangGraph-Humanitarian-Report-Agent](https://github.com/Ifsaurabh/LangGraph-Humanitarian-Report-Agent)
