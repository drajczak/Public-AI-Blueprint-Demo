<p align="left">
  <img src="assets/nordic-heavy-logo.jpg" alt="Nordic Heavy Equipment" width="140" />
</p>

# Public AI Blueprint Demo

Pre-configuration AI blueprint and n8n demo for B2B quote handling and tender triage, modeled on a **fictional company** (*Nordic Heavy Equipment Sp. z o.o.*, NHE).

This repository uses the **6S Orchestration Design Canvas**: 33 fields across 6 layers (`S1 Source`, `S2 Success`, `S3 Safety`, `S4 Steering`, `S5 Switch`, `S6 Sharpen`) and **Human Layer Index** from Pascal Bornet's *The Human-Agent Orchestrator* (2026, [pascalbornet.com/ai-frameworks](https://pascalbornet.com/ai-frameworks/)), organized within an adapted 3-tier delivery model (**Foundation -> Design -> Configuration**) before building in n8n.

> **Methodology legend:** **Atrophy** = loss of human domain skills from over-relying on AI; **Human Layer Index** = quarterly check that staff can still run the process manually; **Solve for N, Not for 1** = fix shared rules, sheets, or prompts rather than patching single records.

---

## Executive summary

Nordic Heavy Equipment (23 operational staff: 15 field sales reps, 5 sales support specialists, 1 marketing specialist, 1 sales director, 1 operations leader) spends **~484 hours per month** across three manual bottlenecks:
1. Assembling ~30 PDF quotes per day (~660/month from field visits) at ~35 to 45 min each (**~440 hours/month**) from scattered Google Workspace files.
2. Reviewing ~5 tender reports per day (~110/month) at ~2 hours/day (**~44 hours/month**).
3. Updating Pipedrive deal stages manually and forwarding website/chat inquiries (~6/month) through marketing.

### Expected impact (AS-IS vs TO-BE)

| Metric | AS-IS | TO-BE Target |
|---|---|---|
| Quote preparation (~660/month) | ~440 h/month (35 to 45 min/quote) | 110 to 165 h/month (10 to 15 min/quote) |
| Daily tender triage (~110/month) | ~44 h/month (~120 min/day) | ~7 h/month (< 20 min/day via HITL-1) |
| Web/email lead routing (~6/month) | Manual by marketing (hours/days) | < 2 min (low-volume quick win) |
| Reallocated capacity | Baseline | **310 to 365 h/month** (~31,000 to 36,500 PLN/mo at 100 PLN/h; capacity, not cash) |
| Estimated CapEx & payback | Baseline | **80 to 110 h** (~12,000 to 16,500 PLN at 150 PLN/h); ~1 to 2 months payback (incl. ramp & OpEx) |
| Unapproved below-base discounts | Possible by human error | **0%** (Director approves `< base`; Sales Support reviews all other quotes) |

---

## Process architecture (AS-IS vs TO-BE)

### AS-IS process

<a href="assets/02_process_as_is.svg"><img src="assets/02_process_as_is.svg" alt="BPMN 2.0 AS-IS Diagram" width="100%"></a>

*(Click diagram to open full-size SVG)*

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

### TO-BE process (n8n + Pipedrive + Google Sheets + Send-and-Wait HITL)

<a href="assets/03_process_to_be.svg"><img src="assets/03_process_to_be.svg" alt="BPMN 2.0 TO-BE Diagram" width="100%"></a>

*(Click diagram to open full-size SVG)*

```mermaid
flowchart TD
    S1["Trigger 1: Header-Auth Webhook"] --> KS{"ai_enabled = true? (Fail-Closed)"}
    S2["Trigger 2: Pipedrive Stage Change -> Get Deal"] --> KS
    KS -->|"No / Unset (PAUSE)"| MF["Manual Fallback: Sales Support Queue"]
    KS -->|"Yes"| P0["n8n: Parse v1/v2 Payload, CPV Filter & Mask IDs"]
    P0 --> R{"Route: Tender, New Lead, or Quote?"}
    R -->|"New Lead (Web / Email)"| LD["Create Regional Lead Deal (16 Voivodeships)"]
    R -->|"Tender"| L1["Check Link HTTP 200"]
    L1 -->|"Not 200"| FL["Flag Broken Link & Continue (S51)"]
    L1 -->|"200 OK"| AI["EU-Hosted LLM Classify Tender (Masked IDs)"]
    FL --> AI
    AI -->|"Error"| MF
    AI --> H1["HITL-1 (Sales Support): Tender Approval (4h)"]
    H1 -->|"Rejected"| AR["Log Rejected Tender"]
    H1 -->|"Timeout 4h"| ES1["Escalate Tender Timeout to Ops Leader"]
    H1 -->|"Approved"| TD["Create Tender Bid Deal in Pipedrive"]
    R -->|"Quote (Field Visit / HITL-2)"| GS["Google Sheets: Filtered Lookup (alwaysOutputData)"]
    GS --> G1{"Valid price < base_price?"}
    G1 -->|"Yes (< base ONLY)"| DH["HITL-2b (Sales Director): Approve Discount (4h)"]
    G1 -->|"No (>= base or missing)"| SH["HITL-2c (Sales Support): Review Quote (4h)"]
    DH --> QD{"Quote Approved?"}
    SH --> QD
    QD -->|"Rejected"| RJ["Notify Deal Owner: Re-enter Stage 2 After Edit"]
    QD -->|"Timeout 4h"| ES2["Escalate Quote Timeout to Ops Leader"]
    QD -->|"Approved"| DR["Create Gmail Draft (HITL-3) & Update Deal Stage"]
```

---

## n8n workflow canvas (screenshots)

![NHE n8n Orchestration Overview](assets/nhe_n8n_workflow_overview.svg)

Zones 1 and 2 (Header-Auth Webhook, Pipedrive Stage Guard & Get Deal, Fail-Closed Kill-Switch, ID Masking, and 16-Region Lead Routing):

![n8n Zones 1 and 2 Ingest and Lead Routing](assets/n8n_zones_1_2_ingest_routing.jpg)

Zones 3 and 4 (Tender HTTP 200 Check, EU-Hosted LLM Triage, Filtered Google Sheets Base-Price Lookup, Director `< Base` vs Sales Support HITL, and Local 4h Timeout Escalation):

![n8n Zones 3 and 4 Tender and Quote Bands](assets/n8n_zones_3_4_tender_quote.jpg)

> **Note on warning badges & layout:** Red exclamation icons on Pipedrive and Header-Auth Webhook nodes indicate credentials intentionally left unwired for safe public export.

Exported 27-node n8n workflow JSON (27 functional nodes + 4 stage zones): [workflows/n8n/nhe_rfq_and_tender_orchestration.json](workflows/n8n/nhe_rfq_and_tender_orchestration.json).

---

## Known limitations and what is mocked

1. **Fictional company:** *Nordic Heavy Equipment Sp. z o.o.* is a fictional industrial company modeled on real B2B sales mechanics without any proprietary client data, prices, or endpoints.
2. **Placeholder external endpoints, custom hashes & credentials:** The n8n export strips personal credential IDs and uses placeholder URLs (`eu-llm-gateway.example`, `NHE_PRICE_LIST_SHEET_ID`) and placeholder Pipedrive custom-field keys (`MODEL_FIELD_KEY = 'cf_machine_model_hash_demo'`, `REGION_FIELD_KEY = 'cf_voivodeship_hash_demo'`). Replace these constants in node `2a` with your tenant's 40-character Pipedrive field hashes.
3. **Regex ID masking vs free-text PII:** B2C intake excludes street addresses, and node `2a` masks Polish NIP, email addresses, and 9-digit phone numbers via regex before calling the EU LLM. Free-text names or addresses typed inside an unstructured message body are not NER-redacted in this demo.
4. **PDF rendering, audit log & stage timing:** The Gmail draft node prepares the clean client message; attaching a rendered binary PDF requires connecting an HTML-to-PDF or Google Docs export node. Audit logging (`S37`) relies on n8n execution history in this demo (production adds an append-only DB/Data Table write on every HITL decision). Node `4e` sets the deal stage to `Draft Ready` before manual HITL-3 dispatch; re-triggering after a returned quote requires moving the deal back to Stage 1 and re-entering Stage 2 (`Quote-Ready`).
5. **Clock-time SLA & n8n `$vars`:** `limitWaitTime` in `sendAndWait` counts 4 clock hours rather than business hours. Using `$vars.ai_enabled` requires a paid n8n plan (on Community Edition, replace with a Data Table or environment lookup).

---

## How to import and validate

1. **Validate the 6S Canvas, BPMN 2.0 XMLs, and n8n JSON locally:**
   ```bash
   python3 scripts/validate_canvas.py \
     --canvas docs/blueprint/04_canvas_state.json \
     --as-is docs/blueprint/02_process_as_is.bpmn \
     --to-be docs/blueprint/03_process_to_be.bpmn \
     --n8n workflows/n8n/nhe_rfq_and_tender_orchestration.json
   ```
   This runs 5 Deployment Readiness (DR) and 10 Cross-Layer Consistency (CC) checks (**15/15 PASS**).
2. **Open BPMN 2.0 diagrams:** Open [02_process_as_is.bpmn](docs/blueprint/02_process_as_is.bpmn) or [03_process_to_be.bpmn](docs/blueprint/03_process_to_be.bpmn) in Camunda Modeler or [bpmn.io](https://demo.bpmn.io/) (both include `<bpmndi:BPMNDiagram>` layouts).
3. **Import into n8n:** In n8n, choose *Import from File* and select [workflows/n8n/nhe_rfq_and_tender_orchestration.json](workflows/n8n/nhe_rfq_and_tender_orchestration.json), then wire your Gmail, Pipedrive, and Google Sheets credentials.

---

## Blueprint artifacts

1. [01_discovery_and_audit.md](docs/blueprint/01_discovery_and_audit.md): 12-pillar AI discovery, EU AI Act classification (`minimal`), ISO/IEC 42001 alignment, McKinsey QuantumBlack 5-layer ROI model, and CapEx/OpEx breakdown.
2. [02_process_as_is.bpmn](docs/blueprint/02_process_as_is.bpmn): ISO/IEC 19510 BPMN 2.0 XML with `<bpmndi:BPMNDiagram>` for the current manual process.
3. [03_process_to_be.bpmn](docs/blueprint/03_process_to_be.bpmn): ISO/IEC 19510 BPMN 2.0 XML with `<bpmndi:BPMNDiagram>`, `PT4H` timer and error boundary events, and manual fallback.
4. [04_canvas_state.json](docs/blueprint/04_canvas_state.json): 6S Orchestration Design Canvas (33 fields across 6 layers).
5. [05_baseline_record.md](docs/blueprint/05_baseline_record.md): Audit trail and `validate_canvas.py` results (15/15 PASS).
6. [06_governance_report.md](docs/blueprint/06_governance_report.md): 12-section governance report and bridge to Tier 3 implementation.
7. [scripts/validate_canvas.py](scripts/validate_canvas.py): Automated DR/CC and BPMN 2.0 structural validator.

---

## About the author

**Dominik Rajczak** — AI Implementation & Automation Architect.  
I design governance-first B2B AI workflows combining discovery, BPMN 2.0 process mapping, human-in-the-loop controls, and n8n orchestration.  
GitHub: [@drajczak](https://github.com/drajczak)

## License

This project is licensed under the [MIT License](LICENSE).
