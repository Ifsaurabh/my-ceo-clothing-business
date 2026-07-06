# My CEO

An agentic AI system that manages the complete order-to-delivery lifecycle of a clothing manufacturing business remotely. The owner inputs an order; a network of 38 coordinated agents handles everything else autonomously, escalating only key decisions back to the owner for approval.

Built as a portfolio project by [Saurabh Sagar](https://github.com/Ifsaurabh), demonstrating production-grade agentic AI system design beyond typical RAG/chatbot demos — real business logic, real multi-agent orchestration, real deployed infrastructure.

---

## Status: In active development — Infrastructure complete, building agents

---

## Architecture

38 nodes total, fully locked:

- **1 Master Orchestrator** (CEO) — coordinates 4 unit orchestrators only, never talks to individual agents
- **1 Critic Agent** (peer-level internal auditor) — independently verifies every agent output against source
- **3 Unit Orchestrators**: Operations Core, Intelligence & Output, Support & Interface
- **1 Edge Case Handler** — cancellations, partial deliveries, failure recovery
- **7 Departments, 4 Supervisors, 7 Department Heads, 21 Operational Agents**

Full per-agent specifications (prompts, inputs, tools, outputs) documented in `my-ceo-planning.md`.

### Key design decisions
- Finance activates immediately on order arrival, in parallel with Operations
- Procurement runs on every order regardless of stock status — always evaluates supplier options
- Intelligence Agents are strictly event-driven (4 trigger points only) — not always-on
- 3-mode owner chatbot: **Query** (read-only), **Command** (confirmed actions), **Intelligence** (RAG only, no writes)
- Owner-triggered partial delivery support
- Festival calendar in Postgres — agents reference it for demand forecasting
- MCP integrations planned: Shiprocket, Google Sheets, Inventory DB
- Nothing depends on local-only storage or execution — every component is cloud-deployable

---

## Tech Stack

| Layer | Technology |
|---|---|
| Agent framework | LangGraph, LangChain |
| LLM | Claude Haiku (`claude-haiku-4-5-20251001`) |
| Database | PostgreSQL via [Neon](https://neon.tech) (serverless, AWS Singapore, free tier) |
| Vector store | Pinecone — index `my-ceo-knowledge`, 6 namespaces |
| Embeddings | `all-MiniLM-L6-v2` |
| Human input — daily ops | Google Sheets (GCP API + service account) |
| Human input — orders | Streamlit |
| Observability | LangSmith |
| Evaluation | RAGAS |
| File storage | AWS S3 |
| Deployment | Docker, Azure B1S VM (compute), AWS S3 |
| Integrations (planned) | Shiprocket MCP, Google Sheets MCP, Inventory DB MCP |

---

## Infrastructure

### Neon Postgres — LIVE
- 26 tables, all live in Neon (AWS Singapore)
- Env var: `NEON_DB_URL`

### Google Sheets — LIVE
Connected via GCP project `my-ceo-501509` (Sheets API + service account):
- **Attendance & Production sheet** — daily employee attendance, log times, pieces completed
- **Utility sheet** — daily electricity, water, meals, misc costs

### Pinecone Knowledge Base — LIVE
- Index: `my-ceo-knowledge` (aws us-east-1)
- 25 sources (21 web, 4 PDF) ingested across 6 namespaces
- 3,720 chunks — `RecursiveCharacterTextSplitter` (500 tokens / 100 overlap)
- Stable chunk IDs: `source_X_chunk_Y`

| Namespace | Content |
|---|---|
| `market_trends` | Ministry of Textiles reports, IBEF, FICCI, CITI industry data |
| `fabric_knowledge` | GSM guides, fabric types, Indian climate fabric guide |
| `production_ops` | Garment costing, CMT breakdowns, SMV, production timelines |
| `suppliers_procurement` | Surat, Tirupur, Ludhiana, Bhilwara cluster guides |
| `pricing_business` | GST rates, HSN codes, wholesale/retail margin norms |
| `seasonal_demand` | Festive demand, summer/winter patterns, ethnic wear trends |

---

## Database

26-table PostgreSQL schema covering:

- **Master data**: customers, suppliers, products, employees
- **Orders**: orders, order_sizes, garment_spec, customization, branding, order_accessories
- **Inventory & procurement**: inventory, order_inventory_check, purchase_orders
- **Production**: production_tracking, quality_control
- **Daily operational feeds**: daily_attendance, daily_utility (synced from Google Sheets)
- **Finance**: pricing, payments
- **Logistics**: packaging, delivery
- **Reference & system**: rates, festival_calendar, returns_issues, documents, internal_tracking, error_log, chatbot_interactions

Notable schema decisions:
- `daily_attendance.working_hours` is a `GENERATED ALWAYS AS` column (computed from log_in/log_out — never stored manually)
- `daily_utility` cost columns are `GENERATED ALWAYS AS` (units × rate, snapshotted per day)
- `rates` table supports historical rate tracking via `effective_from`/`effective_to`
- `NEON_DB_URL` is the exact env var name — used everywhere

---

## Project Structure

```
my-ceo-plus-chatbot/
├── .env                                      # secrets (gitignored)
├── .gitignore
├── my-ceo-planning.md                        # full 38-agent specs (prompts, tools, outputs)
├── input_database/
│   ├── schema.sql                            # full Postgres DDL (26 tables)
│   ├── create_tables.py                      # executes schema.sql against Neon
│   ├── seed_config.py                        # seeding rules, ranges, realism params
│   ├── seed_master_data.py                   # one-time master data seed (run once)
│   ├── seed_monthly_data.py                  # re-runnable monthly demo data seed
│   ├── seed_and_sync_daily_data.py           # real Attendance/Utility Agent logic
│   ├── gcp_service_account_key.json          # gitignored
│   └── knowledge_sources/
│       ├── knowledge_sources.py              # 25 source URLs across 6 categories
│       └── ingest_to_pinecone.py             # chunks, embeds, upserts to Pinecone
└── streamlit_app/
    ├── order_sheet.py                        # owner order intake form
    ├── user_attendance_sheet.py              # daily attendance entry
    └── user_utility_sheet.py                 # daily utility entry
```

---

## Setup

1. Clone the repo and create/activate a Python 3.11 virtual environment
2. `pip install -r requirements.txt`
3. Create `.env` with:
   ```
   NEON_DB_URL=your_neon_pooled_connection_string
   PINECONE_API_KEY=your_pinecone_api_key
   ```
4. Place GCP service account key at `input_database/gcp_service_account_key.json`
5. Run `python input_database/create_tables.py` — creates schema in Neon
6. Run `python input_database/seed_master_data.py` — one-time master data (run once only)
7. Run `python input_database/seed_monthly_data.py` — demo order data for current month
8. Run `python input_database/seed_and_sync_daily_data.py` — sync Sheets → Postgres
9. Run `python input_database/knowledge_sources/ingest_to_pinecone.py` — build knowledge base

---

## Roadmap

- [x] Architecture design (38-node multi-agent system, fully locked)
- [x] PostgreSQL schema design & deployment (Neon, 26 tables live)
- [x] Google Sheets integration (Attendance + Utility, GCP service account)
- [x] Full demo data seeding (June 2026 — master data + orders + daily ops)
- [x] Pinecone knowledge base (3,720 chunks, 6 namespaces)
- [ ] Streamlit order intake form — *in progress*
- [ ] Streamlit attendance & utility entry forms
- [ ] Inventory Agent
- [ ] Purchase Order (PO) Agent
- [ ] Basic Orchestrator (end-to-end wiring)
- [ ] Full 38-agent build-out per locked architecture
- [ ] Cloud deployment (Azure B1S VM + Docker + AWS S3)

---

## Related Projects

- [RAG-Humanitarian-Risk-Analysis-India](https://github.com/Ifsaurabh/RAG-Humanitarian-risk-analysis-india) — live RAG system
- [LangGraph-Humanitarian-Report-Agent](https://github.com/Ifsaurabh/LangGraph-Humanitarian-Report-Agent) — live autonomous agent
