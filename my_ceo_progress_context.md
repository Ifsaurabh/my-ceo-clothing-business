# My CEO — Progress Context Prompt
*Paste this at the start of a new chat to resume exactly where we left off.*

---

## Who I am
- Name: Saurabh
- Goal: Agentic AI Engineer
- OS: Windows | VS Code + Jupyter | Git Bash terminal
- Python: venv311 at `G:\Projects\venv311`
- Project path: `G:\Projects\agentic-ai\my-ceo-plus-chatbot`
- LLM: `claude-haiku-4-5-20251001`

## My learning style — follow strictly
- Learn by building — problem before code, attempt before hints, hint before full answer
- One thing at a time, no batching
- When building files/scripts: guide step by step, don't dump the whole file unless I explicitly ask
- Direct, unpadded feedback — no filler

---

## What My CEO is
Agentic AI system managing the complete order-to-delivery lifecycle of a clothing manufacturing business. Owner inputs order → 38 agents handle everything autonomously → owner approves only key decisions.

Full architecture (38 nodes) is **fully locked** — detailed per-agent specs live in `my-ceo-planning.md`.

---

## Tech Stack (all decided, locked)
| Layer | Technology |
|---|---|
| Agent framework | LangGraph, LangChain |
| LLM | `claude-haiku-4-5-20251001` |
| Database | Neon Postgres (serverless, AWS Singapore, free tier) |
| Vector store | Pinecone (serverless, index: `my-ceo-knowledge`, 6 namespaces) |
| Human input — daily ops | Google Sheets (GCP, service account) |
| Human input — orders | Streamlit (not built yet) |
| Observability | LangSmith |
| Evaluation | RAGAS |
| File storage | AWS S3 |
| Deployment | Docker, Azure B1S VM |

**Key config:**
- Neon env var: `NEON_DB_URL` (exact name — use everywhere)
- GCP project: `my-ceo-501509`
- Service account key: `input_database/gcp_service_account_key.json` (gitignored)
- Pinecone index: `my-ceo-knowledge` (not created yet — done during ingestion pipeline build)

---

## Current Folder Structure
```
my-ceo-plus-chatbot/
├── .env                                    (NEON_DB_URL + secrets, gitignored)
├── .gitignore
├── my-ceo-planning.md                      (full 38-agent architecture specs)
├── my_ceo_progress_context.md              (this file)
├── requirements.txt
├── test.ipynb
└── input_database/
    ├── schema.sql                          (full DDL, ~26 tables — LIVE in Neon)
    ├── create_tables.py                    (executed — tables created)
    ├── seed_config.py                      (all seeding rules & ranges)
    ├── seed_master.py                      (executed — master data live)
    ├── seed_and_sync_daily_data.py         (executed — Sheets → Neon sync)
    ├── seed_monthly_data.py                (executed — June 2026 orders live)
    ├── gcp_service_account_key.json        (gitignored)
    └── knowledge_sources/
        └── knowledge_sources.py            (25 URLs, 6 categories — ready for ingestion)
```

---

## Database — Full Status (Neon Postgres)

**All ~26 tables LIVE. Data status:**

| Table | Status | Source |
|---|---|---|
| `suppliers` | ✅ 9 rows | seed_master.py |
| `employees` | ✅ 12 rows (8 initial + 4 late joiners) | seed_master.py |
| `products` | ✅ 11 rows | seed_master.py |
| `rates` | ✅ 4 rows (electricity, water, meals, misc) | seed_master.py |
| `festival_calendar` | ✅ 3 rows | seed_master.py |
| `inventory` | ✅ 15 rows | seed_master.py |
| `daily_attendance` | ✅ 296 rows (June 2026) | seed_and_sync_daily_data.py ← Google Sheets |
| `daily_utility` | ✅ 28 rows (June 2026) | seed_and_sync_daily_data.py ← Google Sheets |
| `error_log` | ✅ 3 rows (2 blank logout, 1 blank utility) | seed_and_sync_daily_data.py |
| `customers` | ✅ 22 rows | seed_monthly_data.py |
| `orders` | ✅ 28 rows (June 2026) | seed_monthly_data.py |
| `order_sizes` | ✅ 28 rows | seed_monthly_data.py |
| `garment_spec` | ✅ 28 rows | seed_monthly_data.py |
| `customization` | ✅ 28 rows | seed_monthly_data.py |
| `branding` | ✅ 28 rows | seed_monthly_data.py |
| `order_accessories` | ✅ ~70 rows | seed_monthly_data.py |
| `order_inventory_check` | ✅ 22 rows (in_production+ orders) | seed_monthly_data.py |
| `purchase_orders` | ✅ ~10 rows (partial/insufficient stock) | seed_monthly_data.py |
| `production_tracking` | ✅ 22 rows | seed_monthly_data.py |
| `quality_control` | ✅ 15 rows (qc_packing+ orders) | seed_monthly_data.py |
| `packaging` | ✅ 15 rows | seed_monthly_data.py |
| `delivery` | ✅ 8 rows (delivered + delayed) | seed_monthly_data.py |
| `pricing` | ✅ 28 rows | seed_monthly_data.py |
| `payments` | ✅ 28 rows | seed_monthly_data.py |
| `internal_tracking` | ✅ 28 rows | seed_monthly_data.py |
| `returns_issues` | ⬜ Empty | Real usage only |
| `documents` | ⬜ Empty | Real usage only |
| `chatbot_interactions` | ⬜ Empty | Real usage only |

**Order lifecycle distribution (June 2026):**
- 7 Delivered (Closed, Paid)
- 1 Delayed (dispatched, no delivery)
- 7 QC/Packing stage
- 7 In Production stage
- 6 New orders

---

## Google Sheets (GCP)

| Sheet | Spreadsheet ID | Tab | Status |
|---|---|---|---|
| Attendance | `1UmI63LHLnTZGP4jDLqqobqOKlN3XhGkZtjqwIPeSv6w` | `Attendance_Production` | ✅ 298 rows (June 2026) |
| Utility | `1JwuH_yzNFqW6vAeTqyBRiMTny8O6BXO_BcSPyqAITF8` | `Utility` | ✅ 29 rows (June 2026) |

**Deliberate error rows (for agent testing):**
- Attendance: 2 blank logout rows (employee 5, Jun 8 & Jun 23), 2 absent employees (emp 1 Jun 13, emp 2 Jun 28)
- Utility: Jun 5 row missing entirely, Jun 16 units blank

---

## Pinecone Knowledge Base — Status

**Index:** `my-ceo-knowledge` (not yet created — happens during ingestion pipeline build)

**6 Namespaces planned:**
| Namespace | Sources |
|---|---|
| `market_trends` | 6 (3 PDFs + 3 web) |
| `fabric_knowledge` | 4 (web) |
| `production_ops` | 4 (web) |
| `suppliers_procurement` | 3 (web) |
| `pricing_business` | 3 (web) |
| `seasonal_demand` | 5 (1 PDF + 4 web) |

**25 URLs collected** in `input_database/knowledge_sources/knowledge_sources.py` — ready for ingestion.
**Ingestion pipeline not built yet.**

---

## What's Done ✅
- [x] Architecture design (38-node, fully locked)
- [x] PostgreSQL schema (~26 tables, live in Neon)
- [x] Google Sheets setup (2 sheets, GCP service account)
- [x] Google Sheets filled with June 2026 demo data (attendance + utility)
- [x] `seed_master.py` — built & executed
- [x] `seed_and_sync_daily_data.py` — built & executed (this IS the real agent logic)
- [x] `seed_monthly_data.py` — built & executed
- [x] Pinecone knowledge base planned (index + 6 namespaces)
- [x] 25 knowledge source URLs collected across 6 categories

## What's NOT Done Yet ❌
- [ ] Pinecone ingestion pipeline (`knowledge_ingestion.py`)
- [ ] Streamlit order intake form
- [ ] Inventory Agent
- [ ] Purchase Order Agent
- [ ] Basic Orchestrator (wiring agents end-to-end)
- [ ] Full 38-agent build-out
- [ ] Azure B1S VM setup & Docker deployment

## Immediate Next Steps (in order)
1. **Streamlit order intake form** — owner submits new orders
2. **Pinecone ingestion pipeline** — load 25 URLs into vector DB
3. **Inventory Agent**
4. **Purchase Order Agent**
5. **Basic Orchestrator**
