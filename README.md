# Public AI Blueprint Demo

Pre-configuration AI blueprint and n8n demo for B2B quote handling and tender triage, modeled on a **fictional company** (*Nordic Heavy Equipment Sp. z o.o.*, NHE).

This repository demonstrates how to close **Foundation (Tier 1)** and **Design (Tier 2)** before building **Configuration (Tier 3)** in n8n, following Pascal Bornet's 3-tier and **6S Orchestration Design Canvas** (`S11` to `S68`) methodology.

> **Methodology legend:** **Atrophy** = loss of human domain skills from over-relying on AI; **Human Layer Index** = quarterly check that staff can still run the process manually; **Solve for N, Not for 1** = fix shared rules, sheets, or prompts rather than patching single records.

---

## Executive summary

Nordic Heavy Equipment (23 operational staff: 15 field sales reps, 5 sales support specialists, 1 marketing specialist, 1 sales director, 1 operations leader) spends **~484 hours per month** on two manual bottlenecks:
1. Assembling ~30 PDF quotes per day (~660/month from field visits) at ~35 to 45 min each (**~440 hours/month**) from scattered Google Workspace files.
2. Reviewing ~5 tender reports per day (~110/month) at ~2 hours/day (**~44 hours/month**), while logging deals manually into an unmaintained MySQL CRM.

### Expected impact (AS-IS vs TO-BE)

| Metric | AS-IS | TO-BE Target |
|---|---|---|
| Quote preparation (~660/month) | ~440 h/month (35 to 45 min/quote) | 110 to 165 h/month (10 to 15 min/quote) |
| Daily tender triage (~110/month) | ~44 h/month (~120 min/day) | ~7 h/month (< 20 min/day via HITL-1) |
| Web/email lead routing (~6/month) | Manual by marketing (hours/days) | < 2 min (low-volume quick win) |
| Capacity recovered | Baseline | **310 to 365 h/month** (~31,000 to 36,500 PLN/mo at 100 PLN/h) |
| Estimated CapEx & payback | Baseline | **120 to 160 h** (~18,000 to 24,000 PLN); ~1-month payback |
| Unapproved below-base discounts | Possible by human error | **0%** (Google Sheets floor + Director Send-and-Wait gate) |

---

## Process architecture (AS-IS vs TO-BE)

### AS-IS process

```mermaid
flowchart TD
    A["Inquiry (Web, Email, Chat), Field Visit, or Tender Report"] --> B{"Channel?"}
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

### TO-BE process (n8n + Pipedrive + Google Sheets + Send-and-Wait HITL)

```mermaid
flowchart TD
    S1["Trigger 1: WordPress / Email Webhook"] --> KS{"ai_enabled = true? (Fail-Closed)"}
    S2["Trigger 2: Pipedrive Deal (Field Visits)"] --> KS
    KS -->|"No / Unset (PAUSE)"| MF["Manual Fallback: Sales Support Queue"]
    KS -->|"Yes"| P0["n8n: Parse $json.body, CPV Filter & Mask PII"]
    P0 --> R{"Tender or Quote?"}
    R -->|"Tender"| L1["Check Link HTTP 200"]
    L1 -->|"Not 200"| FL["Flag Broken Link (2h SLA)"]
    L1 -->|"200 OK"| AI["EU LLM Classify Tender (Masked PII)"]
    AI --> H1["HITL-1: Send-and-Wait Tender Approval"]
    H1 -->|"Rejected"| AR["Archive Rejected Tender"]
    H1 -->|"Approved"| TD["Create Tender Bid Deal in Pipedrive (2-day docs)"]
    R -->|"Quote / Field Visit"| GS["Google Sheets: Read Authoritative Base Price"]
    GS --> G1{"proposed_price < base_price?"}
    G1 -->|"Yes"| DH["HITL-2b: Sales Director Send-and-Wait Approval"]
    DH -->|"Rejected"| RJ["Notify Rep: Discount Rejected"]
    DH -->|"Approved"| DR["Create Clean Gmail Draft (HITL-3) & Update Pipedrive"]
    G1 -->|"No"| DR
```

---

## n8n workflow canvas (screenshots)

![NHE n8n Orchestration Overview](assets/nhe_n8n_workflow_overview.svg)

Stage 1 (Ingest, `ai_enabled` Kill-Switch, and Manual Fallback):

![n8n Stage 1 Ingest and Kill-Switch](assets/n8n_stage1_ingest_killswitch.jpg)

Stages 2 and 3 (Regex/CPV Triage, EU AI Classification, Pipedrive CRM, Price Floor Gate, and HITL-1/2/3):

![n8n Stages 2 and 3 Triage and HITL](assets/n8n_stage2_3_triage_hitl.jpg)

Exported 25-node n8n workflow JSON: [workflows/n8n/nhe_rfq_and_tender_orchestration.json](workflows/n8n/nhe_rfq_and_tender_orchestration.json).

---

## Known limitations and what is mocked

1. **Fictional company:** *Nordic Heavy Equipment Sp. z o.o.* is a fictional industrial company modeled on real B2B sales mechanics without any proprietary client data, prices, or endpoints.
2. **Placeholder external endpoints & credentials:** The n8n export strips personal credential IDs and uses placeholder URLs (`eu-llm-gateway.example`, `NHE_PRICE_LIST_SHEET_ID`) for the EU LLM classifier, Google Sheets price list, and Pipedrive instance.
3. **PDF rendering step:** The Gmail draft node prepares the clean client message; attaching the rendered binary PDF requires connecting an external HTML-to-PDF or Google Docs export node in production.
4. **Screenshots vs latest export:** The two screenshots above were captured on the initial 15-node draft before upgrading the exported JSON to 25 nodes (adding the Pipedrive field-visit trigger, Google Sheets base-price lookup, HTTP 200 gate, and `sendAndWait` approvals).

---

## How to import and validate

1. **Validate the 6S Canvas and BPMN 2.0 XMLs locally:**
   ```bash
   python3 scripts/validate_canvas.py \
     --canvas docs/blueprint/04_canvas_state.json \
     --as-is docs/blueprint/02_process_as_is.bpmn \
     --to-be docs/blueprint/03_process_to_be.bpmn
   ```
   This runs 5 Deployment Readiness (DR) and 9 Cross-Layer Consistency (CC) static structural checks (**14/14 PASS**).
2. **Open BPMN 2.0 diagrams:** Open [02_process_as_is.bpmn](docs/blueprint/02_process_as_is.bpmn) or [03_process_to_be.bpmn](docs/blueprint/03_process_to_be.bpmn) in Camunda Modeler or [bpmn.io](https://demo.bpmn.io/) (both include `<bpmndi:BPMNDiagram>` layouts).
3. **Import into n8n:** In n8n, choose *Import from File* and select [workflows/n8n/nhe_rfq_and_tender_orchestration.json](workflows/n8n/nhe_rfq_and_tender_orchestration.json), then wire your Gmail, Pipedrive, and Google Sheets credentials.

---

## Blueprint artifacts

1. [01_discovery_and_audit.md](docs/blueprint/01_discovery_and_audit.md): 12-pillar AI discovery, EU AI Act classification (`minimal`), ISO/IEC 42001 alignment, McKinsey QuantumBlack 5-layer ROI model, and CapEx/OpEx breakdown.
2. [02_process_as_is.bpmn](docs/blueprint/02_process_as_is.bpmn): ISO/IEC 19510 BPMN 2.0 XML with `<bpmndi:BPMNDiagram>` for the current manual process.
3. [03_process_to_be.bpmn](docs/blueprint/03_process_to_be.bpmn): ISO/IEC 19510 BPMN 2.0 XML with `<bpmndi:BPMNDiagram>`, `PT4H` timer and error boundary events, and manual fallback.
4. [04_canvas_state.json](docs/blueprint/04_canvas_state.json): 6S Orchestration Design Canvas (`S11` to `S68`).
5. [05_baseline_record.md](docs/blueprint/05_baseline_record.md): Audit trail and `validate_canvas.py` results (14/14 PASS).
6. [06_governance_report.md](docs/blueprint/06_governance_report.md): 12-section governance report and bridge to Tier 3 implementation.
7. [scripts/validate_canvas.py](scripts/validate_canvas.py): Automated DR/CC and BPMN 2.0 structural validator.

---

## About the author

**Dominik Rajczak** — AI Implementation & Automation Architect.  
I design governance-first B2B AI workflows combining discovery, BPMN 2.0 process mapping, human-in-the-loop controls, and n8n orchestration.  
GitHub: [@drajczak](https://github.com/drajczak)

## License

This project is licensed under the [MIT License](LICENSE).
