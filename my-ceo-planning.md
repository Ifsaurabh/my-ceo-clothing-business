# My CEO — Master Planning Document (v2 — Updated)
*Supersedes/extends my-ceo-planning.md with hierarchy design, tooling decisions, 
and build order agreed in later sessions.*

---

## 1. ORCHESTRATION FRAMEWORK — FINAL DECISION

**LangGraph is used for the ENTIRE system.** Not CrewAI, not AutoGen.

Reasoning:
- Already have real production LangGraph experience (Project 2 — 4-node 
  StateGraph, conditional routing, LangSmith tracing)
- Mixing frameworks (e.g., CrewAI for one department, LangGraph for another) 
  adds integration complexity with no clear benefit
- CrewAI/AutoGen remain checklist learning topics only (Tier 3, Section 17) — 
  may be explored later as a small standalone demo, never integrated into 
  My CEO's core architecture

---

## 2. TOOLING STACK — FINAL DECISIONS

| Category | Choice | Why |
|---|---|---|
| Evaluation | **RAGAS** (not DeepEval) | Already proven in Project 1 |
| Embeddings | **Sentence Transformers** `all-MiniLM-L6-v2` (not OpenAI/Cohere) | Free, local, consistent with Projects 1 & 2 |
| State/persistence | **LangGraph `PostgresSaver` checkpointer**, backed by existing Neon DB (not Redis, not a custom table) | Native LangGraph mechanism; no new infra needed |
| Observability | **LangSmith** now; OpenTelemetry/Grafana reserved for infra-level monitoring only at actual Azure deployment | LangSmith is LLM-specific tracing; the other two are general infra monitoring — different purposes, not overlapping |
| Fine-tuning | **Not used in this project** | None of My CEO's tasks require it — RAG + tool-calling + prompt engineering solve every judgment call needed. Deliberate, known gap (LoRA/QLoRA/PEFT) being built separately as a distinct skill track, not forced into this project |

---

## 3. HIERARCHY DESIGN — ROLES & RESPONSIBILITIES PATTERN

This exact pattern repeats at every level of the org chart (Worker → 
Supervisor → Department Head → Unit Orchestrator → Master Orchestrator).

### Worker Agent
- Does its actual job: reads input (from whichever source — Streamlit, 
  Google Sheet, or another agent), writes results to Postgres
- Flags missing data or errors — **never estimates**
- Passes its own tiny findings into shared LangGraph `state`
- Stays deterministic (plain Python) UNLESS genuine ambiguity/judgment is 
  involved (e.g., Inventory Tracker Agent's fuzzy fabric-name matching) — 
  LLM is used only where real ambiguity exists, not applied blanket-wide

### Supervisor
- Oversees ONLY its own workers (not the whole department)
- **Real verification** — not just re-reading a table to confirm a row 
  exists. Cross-signal reasoning: compares multiple workers' findings 
  against each other for internal consistency (e.g., "2 workers absent 
  today AND utility usage is lower than average — internally consistent, 
  makes sense" vs. "everyone present but utility crashed — real anomaly")
- Can produce **suggestions**, not just detection (e.g., "Employee X may 
  need additional support/motivation based on declining output trend")
- Can **re-call any of its workers** (full re-run, not a narrow targeted 
  query) if it needs a fresher/fuller picture before finalizing its report
- Produces ONE tiny combined report (JSON) covering all its workers
- Report held in shared state / LangGraph `PostgresSaver` checkpoint — 
  **TEMPORARY**, overwritten each run, not accumulated as history

### Department Head
- Oversees the WHOLE department (all its Supervisors)
- Receives tiny reports from every Supervisor under it
- Queries **Pinecone** for similar historical patterns (own accumulated 
  memory — separate from or alongside the existing Business Memory 
  namespace) before reasoning
- Can **re-call any Supervisor** (full re-run) if it needs more/fresher data
- Reasons over: today's supervisor reports + retrieved historical patterns
- Produces ONE accumulated department-level report + suggestions
- Report is saved **PERMANENTLY** to Postgres (a real, durable record)
- **Also embeds and stores today's report into Pinecone** — actively 
  building its own long-term pattern memory for future runs, not just 
  reading a static archive

### Unit Orchestrator / Master Orchestrator
- Same pattern, one level higher: coordinates Department Heads (or Unit 
  Orchestrators, for Master), reasons over their accumulated reports, 
  makes higher-level decisions, escalates to the human owner when needed
- Never talks to individual workers directly — always through the chain

### Critic Agent (peer-level, cuts across all layers)
- Independently verifies agent outputs against source — a genuinely 
  separate audit function, distinct from a Supervisor's own verification 
  step (Supervisor checks its own workers' consistency; Critic Agent is 
  an independent, system-wide auditor)

---

## 4. STORAGE DESIGN FOR REPORTS

- **Temporary (Supervisor-level):** LangGraph `PostgresSaver` checkpoint — 
  no custom table needed; overwritten naturally as the graph re-runs
- **Permanent (Department Head-level):** a real Postgres table, e.g.:
  ```sql
  CREATE TABLE department_reports (
      report_id SERIAL PRIMARY KEY,
      department_name VARCHAR(100),
      report_date DATE DEFAULT CURRENT_DATE,
      report_json JSONB,
      created_at TIMESTAMP DEFAULT NOW()
  );
  ```
- **Long-term pattern memory:** Pinecone — Department Head embeds and 
  stores its own permanent reports here for future pattern-matching

---

## 5. COMPLETE AGENT LIST (40 named nodes)

### Top Level
1. Master Orchestrator (CEO) — built LAST
2. Critic Agent — peer-level, independent auditor

### Unit 1 — Operations Core (Dept A, B, C)
3. Unit 1 Orchestrator

**Dept A — Finance**
4. Finance Orchestrator (Head)
5. Operations Cost Agent
6. Logistics Cost Agent
7. Payment Agent
8. Margin Analyst Agent
9. Finance Report Agent

**Dept B — OPS** (structure: 7 workers, 3 supervisors, 1 head)
10. OPS Department Head ✅ BUILT
11. Daily Tracking Supervisor ✅ BUILT
    - 12. Utility Tracker Agent ✅ BUILT
    - 13. Attendance & Production Agent ✅ BUILT
14. Quality Supervisor ✅ BUILT
    - 15. QA Counter Agent ✅ BUILT
    - 16. QA Analyst Agent ✅ BUILT
17. Supply Chain Supervisor ✅ BUILT
    - 18. Inventory Tracker Agent ✅ BUILT
    - 19. Purchase Order Agent ✅ BUILT
    - 20. Shipping Agent ✅ BUILT

**Dept C — Procurement**
21. Procurement Department Head
22. Supplier Intelligence Supervisor
    - 23. Supplier Research Agent
    - 24. Supplier Data Gatherer Agent
25. Supplier Report Agent (direct)
26. Procurement Execution Agent (direct)

### Unit 2 — Intelligence & Output
27. Unit 2 Orchestrator

**Dept D — Intelligence**
28. Intelligence Department Head
29. Procurement Intelligence Agent
30. QA Intelligence Agent
31. Shipping Intelligence Agent
32. Order Intelligence Agent

**Dept E — Report**
33. Report Department Head
34. Report Agent (direct)

### Unit 3 — Support & Interface
35. Unit 3 Orchestrator

**Dept F — Communications**
36. Communications Department Head
37. Owner Notification Agent (direct)
38. Client Notification Agent (direct)

**Dept G — Chatbot**
39. Chatbot — built near the end (routes to everything else)

### Unit 4 — Edge Case Handler
40. Edge Case Handler — standalone, no workers beneath it

---

## 6. BUILD ORDER (bottom-up, confirmed)

### Phase A — Worker Agents (21 total, currently 5 done)
Finance workers → remaining OPS workers (QA Counter, QA Analyst) → 
Procurement workers → Intelligence workers → Report Agent → 
Communications workers

### Phase B — Supervisors (4 total)
Daily Tracking Supervisor (built early, being reworked to new pattern) → 
Quality Supervisor → Supply Chain Supervisor → Supplier Intelligence 
Supervisor

### Phase C — Department Heads (6 total, excluding Chatbot which has no head)
Finance Orchestrator → OPS Department Head → Procurement Department Head → 
Intelligence Department Head → Report Department Head → Communications 
Department Head

### Phase D — Unit Orchestrators (3 total)
Unit 1 → Unit 2 → Unit 3

### Phase E — Top Level (4 total)
Chatbot → Critic Agent → Edge Case Handler → Master Orchestrator (CEO) — 
built LAST

---

## 7. CURRENT STATUS (as of this update)

**Built (plain Python, pre-LangGraph — will be reworked into proper 
LangGraph nodes following the pattern in Section 3):**
- Inventory Tracker Agent (LLM fuzzy-matching + Pinecone industry guidance)
- Purchase Order Agent (mechanical, gap-triggered draft PO creation)
- Shipping Agent (mechanical, Shiprocket rate comparison, booking 
  intentionally disabled pending owner-approval flow)
- Utility Tracker Agent (mechanical, reads Postgres/Sheet, flags missing data)
- Attendance & Production Agent (mechanical, same pattern)
- Basic Orchestrator (simplified, wires Inventory → PO only)
- Daily Tracking Supervisor (first draft, being reworked with real 
  cross-signal verification + re-call capability, per Section 3)

**Not yet built:** everything else in Section 5's list

**Also live/complete (infrastructure, separate from agent build):**
- Neon Postgres (26 tables, seeded)
- Google Sheets (Attendance + Utility — currently unused; Streamlit is the 
  active input path for these)
- Pinecone knowledge base (3,720 chunks, 6 namespaces)
- Streamlit forms: order_sheet.py, user_attendance_sheet.py, 
  user_utility_sheet.py — all tested, working

**Next immediate step:** build the Daily Tracking flow (Utility Agent + 
Attendance Agent + Supervisor) as a real LangGraph StateGraph with 
PostgresSaver checkpointing — establishing the template pattern for every 
other Supervisor/Head going forward.
