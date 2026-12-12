# Public AI Blueprint Demo

Pre-configuration AI blueprint and n8n demo for B2B quote handling and tender triage, modeled on a fictional industrial equipment company (**Nordic Heavy Equipment Sp. z o.o.**).

This repository demonstrates how to close **Foundation (Tier 1)** and **Design (Tier 2)** before building **Configuration (Tier 3)** in n8n.

---

## Executive summary

Nordic Heavy Equipment (15 field sales reps, 5 sales support specialists, marketing, and a sales director) loses 220 to 300 hours per month on three manual bottlenecks:
1. Reviewing around 5 tender reports per day manually (2 hours per day) while bidding on 1 tender per month.
2. Building around 30 PDF quotes per day (2 per rep) from scattered Google Workspace price lists and templates.
3. Logging leads manually into a legacy custom MySQL CRM with incomplete pipeline visibility.

### Expected impact (AS-IS vs TO-BE)

| Metric | AS-IS | TO-BE Target |
|---|---|---|
| Daily tender triage | ~120 min/day | < 20 min/day (HITL-1 review) |
| PDF quote preparation | 35 to 45 min/quote | < 10 min/quote (HITL-2 + PDF draft) |
| Web/email lead routing | Hours or days (manual) | < 2 min (automatic Pipedrive deal) |
| CRM pipeline completeness | Incomplete, manual | 100% logged in Pipedrive CRM |
| Unapproved below-base discounts | Possible by human error | 0% (hard gate + Director approval) |

---

## Process architecture (AS-IS vs TO-BE)

### AS-IS process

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

### TO-BE process (n8n + Pipedrive + 3 HITL gates)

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

---

## n8n orchestration overview

![NHE n8n Orchestration Overview](assets/nhe_n8n_workflow_overview.svg)

### Live n8n workflow canvas

Stage 1 (Ingest, `ai_enabled` Kill-Switch, and Manual Fallback):

![n8n Stage 1 Ingest and Kill-Switch](assets/n8n_stage1_ingest_killswitch.jpg)

Stages 2 and 3 (Regex/CPV Triage, EU AI Classification, Pipedrive CRM, Price Floor Gate, and HITL-1/2/3):

![n8n Stages 2 and 3 Triage and HITL](assets/n8n_stage2_3_triage_hitl.jpg)

Importable anonymized workflow JSON: [workflows/n8n/nhe_rfq_and_tender_orchestration.json](workflows/n8n/nhe_rfq_and_tender_orchestration.json).

Key safeguards built into the workflow:
1. Global `ai_enabled` kill-switch routing to manual Google Workspace templates when disabled or on LLM API failure.
2. GDPR data minimization for private individuals (B2C): captures only first name, email, and voivodeship at inquiry stage, and masks IDs before LLM calls.
3. Three explicit HITL gates: tender link verification (HITL-1), machine configuration and margin with below-base-price director gate (HITL-2), and final PDF/email approval (HITL-3).

---

## Blueprint artifacts

All pre-configuration deliverables passed automated validation (**14/14 PASS**: 5 Deployment Readiness checks and 9 Cross-Layer Consistency checks):

1. [01_discovery_and_audit.md](docs/blueprint/01_discovery_and_audit.md): 12-pillar AI discovery, EU AI Act classification (`limited`), 5-level ROI model, and CapEx/OpEx breakdown.
2. [02_process_as_is.bpmn](docs/blueprint/02_process_as_is.bpmn): ISO/IEC 19510 BPMN 2.0 XML for the current manual process.
3. [03_process_to_be.bpmn](docs/blueprint/03_process_to_be.bpmn): ISO/IEC 19510 BPMN 2.0 XML with Human, Agent, and Systems lanes, boundary error/timeout events, and manual fallback.
4. [04_canvas_state.json](docs/blueprint/04_canvas_state.json): 6S Orchestration Design Canvas (`S11` to `S68`).
5. [05_baseline_record.md](docs/blueprint/05_baseline_record.md): Full audit trail and `validate_canvas.py` results (14/14 PASS).
6. [06_governance_report.md](docs/blueprint/06_governance_report.md): 12-section executive governance report and bridge to Tier 3 implementation.
