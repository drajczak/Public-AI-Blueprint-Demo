# 01. AI Discovery and Pre-Configuration Audit (Phase 0)

## 1. Project initialization fields

| Field | Value |
|---|---|
| `workflow_name` | B2B Quote Handling, Tender Triage, and PDF Offer Generation (NHE) |
| `named_owner` | Operations Leader (Nordic Heavy Equipment Sp. z o.o.) |
| `industry` | Heavy Machinery Sales and Manufacturing (B2B Industrial Equipment) |
| `deployment_stage` | `new design` |
| `complexity` | `hybrid team` (15 field sales reps, 5 sales support specialists, marketing, sales director, n8n orchestration, AI agents) |

---

## 2. 12-Pillar AI Discovery

### Pillar 1. Business problem and bottleneck
Field visits and calls by 15 regional sales reps generate most sales at Nordic Heavy Equipment (NHE). However, the team loses operational capacity in three areas:
1. Manual tender report review takes around 2 hours per day (around 5 tenders per day), while the company bids on 1 tender per month on average.
2. Manual PDF quote creation takes around 30 quotes per day (2 quotes per rep) using scattered price lists and draft templates in Google Workspace.
3. Manual entry into a legacy custom MySQL CRM creates pipeline blind spots, and website or chat inquiries (WordPress) wait for manual forwarding by marketing.

### Pillar 2. Measurable success criteria (KPIs)

| Area | Current state (AS-IS) | Target state (TO-BE) |
|---|---|---|
| Daily tender report review | ~120 min per day | Under 20 min per day (HITL review) |
| PDF quote preparation | 35 to 45 min per quote | Under 10 min per quote (config + HITL) |
| Website and email lead routing | Manual by marketing (hours or days) | Automatic in under 2 min |
| CRM pipeline completeness | Incomplete, irregular updates | 100% of deals logged automatically in Pipedrive |

### Pillar 3. Data state, structure, and API availability
Product specs, price lists (catalog price is 10 to 20% above the base/minimum price), margin rules, and draft PDF templates live in scattered files across Google Workspace. The website form and chat run on WordPress. Tender reports arrive by email from tender portals and pass through an existing Python script (Regex and CPV codes).

The legacy custom MySQL CRM lacks a clean API and blocks reliable automation. This blueprint recommends migrating the sales pipeline to **Pipedrive**, a commercial CRM built for B2B sales teams with native Google Workspace sync and an official n8n integration.

### Pillar 4. Transaction volumes and seasonality
1. Commercial quotes: 2 quotes per day per rep on average (~30 quotes per day, ~600 to 660 per month).
2. Tenders: ~5 reports to review per day (~100 to 110 per month). Selected tenders (~1 per month) take up to 2 business days to prepare.
3. Website inquiries: ~1 inquiry per week (~4 per month).
4. General inbox inquiries: ~2 inquiries per month.

### Pillar 5. Error tolerance and cost of mistakes
Quoting below the base (minimum) price without Sales Director approval directly cuts company margin. Wrong machine configuration, broken tender links, or unverified PDF attachments risk losing contracts and trust. No message or quote can leave the company without human approval.

### Pillar 6. Human-in-the-Loop (HITL) requirements
The process enforces three mandatory HITL gates:
1. HITL-1 (Tender triage): a human verifies Python/AI-selected tenders (link validity and CPV fit) before routing them to regional sales reps.
2. HITL-2 (Configuration and margin): the sales rep selects the machine configuration and margin. If the price drops below the base (minimum) price, the workflow requires Sales Director approval.
3. HITL-3 (Quote dispatch): the sales rep reviews and approves the generated PDF quote and Gmail draft before sending to the client.

### Pillar 7. Integrations and protocols
The n8n orchestrator connects five systems:
1. WordPress (webhook from contact form and chat).
2. Google Workspace / Gmail API (receive tender reports and inquiries, create Gmail drafts, read centralized Google Sheets price lists).
3. Existing Python script (Regex and CPV pre-filtering) executed before AI classification.
4. Pipedrive REST API and webhooks (create deals, assign by voivodeship, update pipeline stages).
5. PDF generator (render quotes from a unified HTML or Google Docs template).

### Pillar 8. Legal and regulatory constraints
1. GDPR data minimization: for B2B clients, the system processes company name, tax ID (NIP), and business email. For private individuals (B2C), initial routing collects only first name, email, and voivodeship (no full street address until contract stage). Personal identifiers are masked before sending text to any LLM.
2. EU AI Act: the system supports internal B2B sales workflows and makes no autonomous legal or credit decisions about individuals. Risk classification is **limited** with mandatory human oversight.
3. ISO/IEC 42001: every model call, below-base-price approval, and HITL decision is logged with timestamp and owner.

### Pillar 9. Organizational readiness and team adoption
The team includes 15 field sales reps (1 per voivodeship, with Silesia and Opole combined), 5 sales support specialists (1 per 3 reps), 1 marketing specialist, and 1 sales director. Automation removes repetitive data entry and PDF assembly while keeping pricing, negotiation, and client relationships in human hands. This protects core sales skills from atrophy.

### Pillar 10. Architectural preferences
All components (n8n, Pipedrive, Google Workspace, and EU-hosted LLM APIs with zero data retention/training) must operate within the European Union for GDPR compliance.

### Pillar 11. Fail-safe and fallback procedures
The workflow includes a global `ai_enabled` switch. Setting `ai_enabled = false` or encountering an LLM API failure routes all inquiries and tender reports to the Manual Fallback queue handled by Sales Support and Marketing using unified Google Workspace templates.

### Pillar 12. Target ownership model
1. Business and safety owner: Operations Leader.
2. Below-base-price approval owner: Sales Director.
3. Technical owner (n8n, Pipedrive, and templates): IT / Automation Administrator.

---

## 3. Impact and Feasibility Matrix

| Initiative | Business Impact | Technical Feasibility | Decision |
|---|---|---|---|
| Automated tender triage (Regex/CPV + AI + HITL) | High | High | Quick Win (MVP) |
| Web/email lead routing to Pipedrive by voivodeship | Medium | High | Quick Win (MVP) |
| PDF quote generator with margin gate and HITL | Very High | High | Quick Win (MVP) |
| Price list centralization in Google Workspace | High | Medium | Prerequisite for PDF generator |
| AI assistant for 2-day tender documentation | High | Low / Medium | Strategic Bet (Phase 2) |

---

## 4. Risk Classification (EU AI Act & ISO/IEC 42001)

The system falls under **Limited Risk** in the EU AI Act. It categorizes B2B inquiries, summarizes tender reports, and prepares draft PDF quotes. Humans keep full decision rights over machine configuration, margin, and client email dispatch. All logs satisfy ISO/IEC 42001 traceability requirements.

---

## 5. 5-Level ROI Model (McKinsey QuantumBlack) and Budget

| ROI Level | Metric | Target / Estimate |
|---|---|---|
| Level 1 (Financial Impact) | Team hours saved and margin protection | Recover 220 to 300 hours per month across sales and support |
| Level 2 (Strategic Outcomes) | Lead response time | Cut response time from hours/days to under 30 min |
| Level 3 (Operational KPIs) | Tender triage and quote assembly time | Cut tender triage by ~80% (from 44 h to ~7 h per month) |
| Level 4 (User Adoption) | Pipedrive pipeline usage | 100% of quotes generated and logged via the new workflow within 60 days |
| Level 5 (Technical Performance) | Link check and routing accuracy | Over 98% accurate territory assignment and 0% unapproved quote sends |

### Budget split (CapEx and OpEx)
1. CapEx (one-time setup): Pipedrive setup and MySQL data migration, Google Workspace price list consolidation, n8n workflow build and testing, and PDF template setup (estimated 40 to 60 engineering hours).
2. OpEx (monthly run): Pipedrive seats (~20 users), EU n8n hosting, low LLM token costs (~750 runs/month after Python Regex/CPV filtering), and HITL review time.

---

## 6. Mirror Process Diagrams (Mermaid)

### Current process (AS-IS)

```mermaid
flowchart TD
    A["Inquiry (Web, Email, Chat) or Tender Report"] --> B{"Channel?"}
    B -->|"Web / Chat"| C["Marketing forwards manually to regional rep"]
    B -->|"Tender Email"| D["Python Regex/CPV script + 2 h/day manual review"]
    B -->|"Field Visit / Call"| E["Rep logs deal manually in MySQL CRM"]
    C --> E
    D -->|"Selected (1/month)"| F["Prepare tender docs (up to 2 business days)"]
    D -->|"Rejected"| Z1["End"]
    E --> G["Search scattered Google Workspace files and build PDF draft"]
    G --> H{"Price below base price?"}
    H -->|"Yes"| I["Sales Director approval"]
    H -->|"No"| J["Rep sends PDF by email"]
    I --> J
    J --> K["Manual MySQL CRM update"]
    K --> Z2["End"]
```

### Target process (TO-BE)

```mermaid
flowchart TD
    S["Start: Inquiry or Tender Report"] --> KS{"ai_enabled = true?"}
    KS -->|"No (Manual Fallback)"| MF["Manual Queue: Sales Support & Marketing"]
    KS -->|"Yes"| R{"Input Type"}
    R -->|"Web / Email"| P1["n8n: Minimize PII & route by voivodeship to Pipedrive"]
    R -->|"Tender"| P2["Python Regex/CPV + EU AI: Classify & check HTTP 200 links"]
    P2 --> H1["HITL-1: Verify tender & links before sending to rep"]
    H1 -->|"Rejected"| E1["Archive in Pipedrive"]
    H1 -->|"Approved"| P1
    P1 --> H2["HITL-2: Rep selects machine config & margin"]
    H2 --> G1{"Below base price?"}
    G1 -->|"Yes"| DH["Sales Director approval gate"]
    G1 -->|"No"| PDF["n8n: Generate PDF quote & Gmail draft"]
    DH -->|"Approved"| PDF
    DH -->|"Rejected"| H2
    PDF --> H3["HITL-3: Rep approves PDF & sends email"]
    H3 --> CRM["Automatic Pipedrive stage update"]
    CRM --> E2["End"]
```
