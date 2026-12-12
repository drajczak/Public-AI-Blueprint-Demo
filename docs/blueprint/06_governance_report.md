# Governance Report: B2B Quote Handling, Tender Triage, and PDF Offer Generation (NHE)

Named Owner: Operations Leader (Nordic Heavy Equipment Sp. z o.o., fictional company)  
Industry: Heavy Machinery Sales and Manufacturing (B2B Industrial Equipment)  
Deployment Stage: `new design` | Complexity: `hybrid team`  
EU AI Act Risk: `minimal` | Autonomy (S4): `human_in_the_loop`

---

## 1. Executive Summary
Nordic Heavy Equipment (NHE, fictional company) loses ~484 team hours per month on manual quote assembly (~440 h/month across ~660 quotes) and manual tender triage (~44 h/month across ~110 reports), while updating Pipedrive pipeline stages manually.

This blueprint introduces n8n orchestration, automated Pipedrive CRM pipeline updates, an EU AI layer on top of the existing Python Regex/CPV script, Google Sheets price-floor lookup, and blocking Send-and-Wait HITL gates. Expected reallocated team capacity is **310 to 365 hours per month** (**31,000 to 36,500 PLN/month** at 100 PLN/h illustrative blended cost) with zero unapproved discounts below the base price.

## 2. Discovery and Audit Summary (12 Pillars)
Full details live in [01_discovery_and_audit.md](01_discovery_and_audit.md). Key findings:
1. Intake channels cover field sales visits (~660 quotes/month via Pipedrive trigger), tender reports (~110/month), WordPress form/chat (~4/month), and general email (~2/month), totaling ~776 runs/month.
2. Authoritative `base_price` values live in Google Sheets so reps cannot bypass the price floor via webhook payloads.
3. GDPR compliance uses B2C data minimization (first name, email, and voivodeship only at intake) and regex masking for NIP and email addresses before any EU LLM call.
4. EU AI Act risk is `minimal` (internal B2B workflow; voluntary HITL; Art. 50 applies only if the WordPress chat uses AI). Logging and ownership are **aligned with ISO/IEC 42001** practices.

## 3. Process Architecture: AS-IS vs TO-BE (BPMN 2.0)
1. [02_process_as_is.bpmn](02_process_as_is.bpmn) maps manual marketing forwarding, the 2-hour daily tender review, and manual PDF assembly, including `<bpmndi:BPMNDiagram>` layout for Camunda Modeler and bpmn.io.
2. [03_process_to_be.bpmn](03_process_to_be.bpmn) separates the process into Human, AI Agent (n8n), and Systems (Pipedrive, Google Sheets, PDF Renderer, CPV Script) lanes, with explicit `<bpmn:errorEventDefinition>` and `<bpmn:timerEventDefinition>` (`PT4H`) boundary events.
3. Approved tenders after HITL-1 route to a dedicated tender-bid Pipedrive deal and documentation track rather than standard machine quotes.

## 4. Tier 1 Foundation: S1 Source (Mandate and Human Foundation)
1. S11 Intent: recover 310 to 365 hours/month while keeping humans in control of pricing and client relationships.
2. S12 and S13 Human capabilities: 23 operational staff (15 field sales reps, 5 sales support specialists, 1 marketing specialist, 1 sales director, 1 operations leader) retain full authority over negotiation, machine selection, and tender risk.
3. S14 Atrophy protection: quarterly manual fallback exercises keep tender-reading and margin-calculation skills sharp.

## 5. S2 Success (Measurable Outcomes and Quality)
1. S21 Outcome: route web/email leads to Pipedrive in under 2 minutes, log approved tenders immediately after HITL-1 review, and prepare quote drafts in 10 to 15 minutes after rep configuration.
2. S24 Quality bar: HTTP 200 tender links and Google Sheets base-price compliance define good output; any unapproved below-base discount or unflagged broken link fails quality.
3. S25 Net business target: recover 310 to 365 hours/month (31,000 to 36,500 PLN/month) and reach 100% pipeline logging in Pipedrive.

## 6. S3 Safety (Boundaries, Access, and Accountability)
1. S31 Named Owner: Operations Leader.
2. S32 Hard constraints: no automatic client sends without HITL-3, Sales Director approves ONLY quotes below Google Sheets `base_price` (all other quotes require Sales Support HITL review), and B2C intake excludes street addresses while regex masks NIP, email, and 9-digit phone numbers before LLM calls.
3. S36 Technical vs human gates: fail-closed `ai_enabled` check runs at intake; HTTP status check runs before HITL-1; Google Sheets price-floor check (`alwaysOutputData: true`) routes strictly below-base quotes to HITL-2b (Director) and all other quotes to HITL-2c (Sales Support) before HITL-3.
4. S38 Least privilege and S39 Input contract: n8n reads only the price-list sheet, creates Gmail drafts, and writes scoped Pipedrive deal fields.
5. S3A Retirement criteria: pause or retire automation if monthly routing errors exceed 5% or two pricing incidents occur.

## 7. S4 Steering (Decision Rights and Autonomy Matrix)
The workflow operates at **Human-in-the-Loop** (`human_in_the_loop`). AI and n8n handle pre-filtering, PII masking, Pipedrive deal creation, Google Sheets lookup, and draft creation. Sales reps log field-visit deals and approve final sends, the Sales Director approves below-base prices via Send-and-Wait, and the Operations Leader owns the fail-closed `ai_enabled` switch.

## 8. S5 Switch (Exceptions, Escalations, and Manual Fallback)
1. S51 and S52 Default state: fail-closed `PAUSE` when `ai_enabled != true`, on LLM timeout (> 30 s), or on 4-hour (`PT4H`) HITL-1 SLA breach.
2. S53 Secondary escalation: overdue items escalate to the Operations Leader for manual Pipedrive assignment.
3. S54 Manual fallback: when paused, all incoming items route directly to Sales Support on Google Workspace templates.

## 9. S6 Sharpen (Drift Control and Human Layer Index)
The Operations Leader spot-checks 10% of quote drafts and rejected tenders weekly (S61) and calibrates Regex/CPV rules monthly with sales (S63). Following *Solve for N, Not for 1*, errors update shared rules rather than single records. Quarterly checks (S66) verify team readiness for Manual Fallback.

## 10. Checkpoint Results: DR (5) & CC (10)
Cross-layer validation ([scripts/validate_canvas.py](../../scripts/validate_canvas.py)) passed **15/15** checks (5 DR and 10 CC across Canvas, BPMN, and n8n JSON). Full scope and results live in [05_baseline_record.md](05_baseline_record.md).

## 11. 5-Layer ROI Model (McKinsey QuantumBlack) and Budget (CapEx / OpEx)
Adapted from [McKinsey QuantumBlack's five-layer framework](https://www.mckinsey.com/capabilities/quantumblack/our-insights/from-promise-to-impact-how-companies-can-measure-and-realize-the-full-value-of-ai):
1. Financial Impact: **31,000 to 36,500 PLN/month** in reallocated team capacity (310 to 365 h/month x 100 PLN/h; capacity value, not direct cash savings).
2. Strategic Outcomes: < 30-min web lead response; 0% unapproved below-base discounts.
3. Operational KPIs: 275 to 330 h/month saved on quotes + ~37 h/month saved on tender triage.
4. User Adoption: 100% of quotes and approved tenders handled via Pipedrive and n8n within 60 days.
5. Technical Performance: 100% HTTP link status checked before LLM (flagged when != 200); 16-voivodeship diacritic-safe routing.
6. Budget: **CapEx 80 to 110 engineering hours** (~12,000 to 16,500 PLN at 150 PLN/h) across Pipedrive webhook/pipeline setup, price-list consolidation, n8n/PDF setup, and UAT (~1 to 2 months payback including adoption ramp and OpEx). Monthly OpEx covers EU n8n hosting and ~780 LLM/workflow runs/month (Pipedrive seats are an existing AS-IS cost).

## 12. Bridge to Tier 3 (Configuration) for Spec-Driven Development (SDD)
1. Exported 27-node n8n workflow (27 functional nodes + 4 stage zones): [nhe_rfq_and_tender_orchestration.json](../../workflows/n8n/nhe_rfq_and_tender_orchestration.json).
2. **Last Human Decision**: production go-live requires wiring live Pipedrive, Google Sheets, EU LLM, and PDF renderer credentials, plus sign-off from the Operations Leader and Sales Director.
