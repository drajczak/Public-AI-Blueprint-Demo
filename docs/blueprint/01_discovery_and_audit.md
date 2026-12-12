# 01. AI Discovery and Pre-Configuration Audit (Phase 0)

> **Methodology note:** This blueprint uses Pascal Bornet's **6S Orchestration Design Canvas** and **Human Layer Index** from *The Human-Agent Orchestrator* (2026, [pascalbornet.com/ai-frameworks](https://pascalbornet.com/ai-frameworks/)), organized into an adapted 3-tier implementation sequence (*Tier 1 Foundation -> Tier 2 Design -> Tier 3 Configuration*). Key terms: **Atrophy** means loss of human domain skills due to over-reliance on AI; **Human Layer Index** tracks whether staff can still execute the process manually during fallback; **Solve for N, Not for 1** means fixing shared rules, sheets, or prompts rather than patching single records.

## 1. Project initialization fields

| Field | Value |
|---|---|
| `workflow_name` | B2B Quote Handling, Tender Triage, and PDF Offer Generation (NHE) |
| `named_owner` | Operations Leader (Nordic Heavy Equipment Sp. z o.o., fictional company) |
| `industry` | Heavy Machinery Sales and Manufacturing (B2B Industrial Equipment) |
| `deployment_stage` | `new design` |
| `complexity` | `hybrid team` (23 operational staff: 15 field sales reps, 5 sales support specialists, 1 marketing specialist, 1 sales director, 1 operations leader) |

---

## 2. 12-Pillar AI Discovery

### Pillar 1. Business problem and bottleneck
Field visits and calls by 15 regional sales reps generate most sales at Nordic Heavy Equipment (NHE, fictional company). The team loses operational capacity in three areas:
1. Manual tender report review takes ~2 hours per day (~5 tenders per day, ~44 hours/month), while the company bids on 1 tender per month on average.
2. Manual PDF quote assembly takes ~35 to 45 min per quote across ~30 quotes per day (~660 quotes/month, or ~440 hours/month) using scattered price lists and draft templates in Google Workspace.
3. Manual pipeline updates in Pipedrive leave deal stages incomplete, and website or chat inquiries (~6/month) wait for manual forwarding by marketing.

### Pillar 2. Measurable success criteria (KPIs)

| Area | Current state (AS-IS) | Target state (TO-BE) |
|---|---|---|
| Daily tender report review | ~120 min/day (~44 h/month) | < 20 min/day (~7 h/month via HITL-1) |
| Quote preparation | 35 to 45 min/quote (~440 h/month) | 10 to 15 min/quote (~110 to 165 h/month) |
| Website and email lead routing | Manual by marketing (hours or days) | Automatic in under 2 min |
| CRM pipeline completeness | Incomplete, manual Pipedrive updates | 100% of deals synced in Pipedrive |

### Pillar 3. Data state, structure, and API availability
Product specs, price lists (catalog price is 10 to 20% above the base/minimum price), margin rules, and draft PDF templates live in scattered files across Google Workspace. The website form and chat run on WordPress. Tender reports arrive by email from tender portals and pass through an existing Python script (Regex and CPV codes).

The sales team uses **Pipedrive** (23 seats) as its CRM, with native Google Workspace sync and official n8n trigger/action nodes, though pipeline stages are currently updated manually.

### Pillar 4. Transaction volumes and seasonality
1. Commercial quotes (primarily from field visits): 2 quotes per day per rep (~30 quotes/day, ~660/month across 22 business days).
2. Tenders: ~5 reports to review per day (~110/month). Selected tenders (~1/month) take up to 2 business days to prepare.
3. Website inquiries: ~1 inquiry per week (~4/month).
4. General inbox inquiries: ~2 inquiries per month.
5. Total estimated workflow runs: ~660 quote/Pipedrive events + ~110 tender runs + ~6 web/email runs = **~776 runs per month** (~780/month).

### Pillar 5. Error tolerance and cost of mistakes
Quoting below the base (minimum) price without Sales Director approval directly cuts company margin. Therefore, `base_price` must be read from an authoritative Google Sheet rather than trusted from a rep's webhook payload. Broken tender links or unverified quote attachments risk losing contracts and trust.

### Pillar 6. Human-in-the-Loop (HITL) requirements
The process enforces three HITL gates:
1. HITL-1 (Tender triage): Sales Support verifies Python/AI-selected tenders via a blocking Send-and-Wait approval before creating a tender bid deal in Pipedrive.
2. HITL-2 / HITL-2b / HITL-2c (Configuration and quote review): the sales rep logs the machine configuration and proposed price in Pipedrive. Quotes strictly below the Google Sheets `base_price` go exclusively to the **Sales Director** (`HITL-2b` Send-and-Wait); all other quotes (`>= base_price` or missing model/price) route to **Sales Support** (`HITL-2c` Send-and-Wait).
3. HITL-3 (Quote dispatch): the sales rep attaches the rendered PDF to the Gmail draft and approves sending to the client.

### Pillar 7. Integrations and protocols
The n8n orchestrator connects:
1. WordPress webhook (website form and chat).
2. Pipedrive trigger and REST API (captures field-visit deals and updates pipeline stages).
3. Google Sheets (authoritative centralized price list for `base_price` lookups).
4. Gmail API (Send-and-Wait approvals for HITL-1 and HITL-2b, plus quote drafts for HITL-3).
5. Python Regex/CPV pre-filter + EU LLM API (with regex PII masking before LLM calls).

### Pillar 8. Legal and regulatory constraints
1. GDPR data minimization: B2B records store company name, tax ID (NIP), and business email. B2C records collect only first name, email, and voivodeship at intake (no full street address until contract stage). NIP, 9-digit phone numbers, and emails are masked via regex before sending text to an LLM.
2. EU AI Act: classified as **Minimal Risk** (internal B2B triage and drafting, with no automated decisions affecting individuals). Human oversight is applied as a voluntary governance practice. Article 50 transparency obligations would apply only if the WordPress chat uses an AI bot.
3. ISO/IEC 42001: decision logging and access controls are **aligned with ISO/IEC 42001** AI management system practices.

### Pillar 9. Organizational readiness and team adoption
The operational team has **23 staff**: 15 field sales reps (1 per voivodeship, Silesia and Opole combined), 5 sales support specialists (1 per 3 reps), 1 marketing specialist, 1 sales director, and 1 operations leader (supported by an existing or external IT/Automation Administrator). Automation removes repetitive CRM entry and draft assembly while keeping pricing, negotiation, and client relationships in human hands.

### Pillar 10. Architectural preferences
All components (n8n, Pipedrive, Google Workspace, and EU-hosted LLM APIs with zero training on client data) must operate within the European Union.

### Pillar 11. Fail-safe and fallback procedures
The `ai_enabled` switch operates **fail-closed** (defaulting to `PAUSE` if unset or not `"true"`). When disabled or on LLM API failure, incoming items route to the Manual Fallback queue handled by Sales Support using Google Workspace templates.

### Pillar 12. Target ownership model
1. Business and safety owner: Operations Leader.
2. Below-base-price approval owner: Sales Director.
3. Technical owner: IT / Automation Administrator (external or existing IT role).

---

## 3. Impact and Feasibility Matrix

| Initiative | Business Impact | Technical Feasibility | Decision |
|---|---|---|---|
| Quote workflow from Pipedrive + Google Sheets + HITL-2b/3 (~660/mo) | Very High | High | Quick Win (Primary ROI driver) |
| Automated tender triage: Regex/CPV + HTTP 200 + AI + HITL-1 (~110/mo) | High | High | Quick Win (MVP) |
| Price list consolidation in Google Sheets | High | Medium | Prerequisite for price-floor gate |
| Web/email lead routing to Pipedrive (~6/mo) | Low (small volume) | High | Low-volume quick win (bundled for CRM completeness) |
| AI assistant for 2-day tender documentation | High | Low / Medium | Strategic Bet (Phase 2) |

---

## 4. Risk Classification (EU AI Act & ISO/IEC 42001)

The system is classified as **Minimal Risk** under the EU AI Act because it performs internal B2B classification and draft preparation. Voluntary human oversight (HITL-1, HITL-2b, HITL-3) prevents unapproved discounts or client sends. Logging and ownership practices are **aligned with ISO/IEC 42001**.

---

## 5. 5-Layer ROI Model (McKinsey QuantumBlack) and Budget

Adapted from McKinsey QuantumBlack's five-layer AI measurement framework ([From promise to impact: How companies can measure and realize the full value of AI](https://www.mckinsey.com/capabilities/quantumblack/our-insights/from-promise-to-impact-how-companies-can-measure-and-realize-the-full-value-of-ai)):

| Layer | Metric | Calculation / Target |
|---|---|---|
| 1. Financial / Business Impact | Reallocated monthly capacity in PLN | 310 to 365 h/month x 100 PLN/h illustrative blended cost = **31,000 to 36,500 PLN/month** (reallocated capacity, not direct cash reduction) |
| 2. Strategic Outcomes | Lead response time and margin protection | Response < 30 min; 0% unapproved below-base discounts |
| 3. Operational KPIs | Hours saved in quotes & tenders | Quotes: ~660 x 25-30 min = **275 to 330 h/mo**; Tenders: ~22 days x 100 min = **~37 h/mo** |
| 4. User Adoption | Pipedrive pipeline usage | 100% of quotes and approved tenders logged in Pipedrive within 60 days |
| 5. Technical Performance | Link check & routing accuracy | 100% HTTP link status checked before LLM; >98% 16-voivodeship routing accuracy |

### Budget split (CapEx and OpEx)
1. **CapEx (one-time build, 80 to 110 engineering hours, ~12,000 to 16,500 PLN at 150 PLN/h):**
   - Pipedrive pipeline cleanup and webhook/field configuration: 15 to 20 h.
   - Google Workspace price-list consolidation into Google Sheets: 20 to 30 h.
   - n8n workflow, Python CPV script integration, and PDF template setup: 30 to 40 h.
   - QA, UAT, and team onboarding: 15 to 20 h.
   - Estimated payback period on reallocated capacity (including adoption ramp and OpEx): **~1 to 2 months**.
2. **OpEx (monthly run):** EU n8n hosting and low LLM API cost (~780 runs/month after Python pre-filtering), plus HITL review time (Pipedrive seats are an existing AS-IS cost).

---

## 6. Mirror Process Diagrams (Mermaid)

### Current process (AS-IS)

```mermaid
flowchart TD
    A["Inquiry (Web, Email, Chat), Field Visit, or Tender Report"] --> B{"Channel?"}
    B -->|"Web / Chat"| C["Marketing forwards manually to regional rep"]
    B -->|"Tender Email"| D["Python Regex/CPV script + 2 h/day manual review"]
    B -->|"Field Visit / Call"| E["Rep logs deal manually in Pipedrive"]
    C --> E
    D -->|"Selected (1/month)"| F["Prepare tender docs (up to 2 business days)"]
    D -->|"Rejected"| Z1["End"]
    E --> G["Search scattered Google Workspace files and build PDF draft"]
    G --> H{"Price below base price?"}
    H -->|"Yes"| I["Sales Director approval"]
    H -->|"No"| J["Rep sends PDF by email"]
    I --> J
    J --> K["Manual Pipedrive stage update"]
    K --> Z2["End"]
```

### Target process (TO-BE)

```mermaid
flowchart TD
    S1["Trigger 1: Header-Auth Webhook"] --> KS{"ai_enabled = true? (Fail-Closed)"}
    S2["Trigger 2: Pipedrive Stage Change -> Get Deal"] --> KS
    KS -->|"No / Unset (PAUSE)"| MF["Manual Fallback: Sales Support Queue"]
    KS -->|"Yes"| P0["n8n: Parse v1/v2 Payload, CPV Filter & Mask PII"]
    P0 --> R{"Route: Tender, New Lead, or Quote?"}
    R -->|"New Lead (Web / Email)"| LD["Create Regional Lead Deal in Pipedrive (owner_id)"]
    R -->|"Tender"| L1["Check Link HTTP 200"]
    L1 -->|"Not 200"| FL["Flag Broken Link & Continue (S51)"]
    L1 -->|"200 OK"| AI["EU LLM Classify Tender (Masked PII)"]
    FL --> AI
    AI -->|"Error"| MF
    AI --> H1["HITL-1: Send-and-Wait Tender Approval (4h)"]
    H1 -->|"Rejected"| AR["Log Rejected Tender"]
    H1 -->|"Timeout 4h"| ES["Escalate to Operations Leader (S53)"]
    H1 -->|"Approved"| TD["Create Tender Bid Deal in Pipedrive"]
    R -->|"Quote (Field Visit / HITL-2)"| GS["Google Sheets: Filtered Lookup (alwaysOutputData)"]
    GS --> G1{"Valid price < base_price?"}
    G1 -->|"Yes (< base ONLY)"| DH["HITL-2b: Sales Director Gate (4h)"]
    G1 -->|"No (>= base or missing)"| SH["HITL-2c: Sales Support Review (4h)"]
    DH --> QD{"Quote Approved?"}
    SH --> QD
    QD -->|"Rejected"| RJ["Notify Deal Owner: Re-enter Stage 2 After Edit"]
    QD -->|"Timeout 4h"| ES2["Escalate Quote Timeout to Ops Leader"]
    QD -->|"Approved"| DR["Create Gmail Draft (HITL-3) & Update Deal Stage"]
```
