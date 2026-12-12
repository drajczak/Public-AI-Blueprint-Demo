# Governance Report: B2B Quote Handling, Tender Triage, and PDF Offer Generation (NHE)

Named Owner: Operations Leader (Nordic Heavy Equipment Sp. z o.o.)  
Industry: Heavy Machinery Sales and Manufacturing (B2B Industrial Equipment)  
Deployment Stage: `new design` | Complexity: `hybrid team`  
EU AI Act Risk: `limited` | Autonomy (S4): `human_in_the_loop`

---

## 1. Executive Summary
Nordic Heavy Equipment (NHE) loses over 200 team hours per month on manual tender report review (~2 hours per day), manual assembly of ~30 PDF quotes per day from scattered Google Workspace files, and manual updates to a legacy custom MySQL CRM.

This blueprint introduces n8n orchestration, migration to Pipedrive CRM, an EU AI layer on top of the existing Python Regex/CPV script, and three Human-in-the-Loop (HITL) gates. Expected impact is 220 to 300 recovered team hours per month and zero unapproved discounts below the base price.

## 2. Discovery and Audit Summary (12 Pillars)
Full details live in [01_discovery_and_audit.md](01_discovery_and_audit.md). Key findings:
1. Intake channels cover WordPress form/chat (1/week), general email (2/month), tender reports (5/day), and field sales visits (~30 quotes/day).
2. Price lists define a catalog price (+10 to 20%) and a base (minimum) price; centralizing these in Google Workspace is a prerequisite for the PDF generator.
3. GDPR compliance uses B2C data minimization (first name, email, and voivodeship only at intake) and PII masking before any EU LLM call.
4. EU AI Act risk is `limited`, backed by an ISO/IEC 42001 decision log.

## 3. Process Architecture: AS-IS vs TO-BE (BPMN 2.0)
1. [02_process_as_is.bpmn](02_process_as_is.bpmn) maps manual marketing forwarding, the 2-hour daily tender review, and manual PDF assembly.
2. [03_process_to_be.bpmn](03_process_to_be.bpmn) separates the process into three lanes: Human, AI Agent and Orchestration (n8n), and Systems and Tools (Pipedrive, Google Workspace, PDF Generator, CPV Script).
3. The TO-BE diagram includes the `ai_enabled = false` kill-switch (Manual Fallback), boundary error and 4-hour SLA timeout events, and three explicit HITL `userTask` nodes.

## 4. Tier 1 Foundation: S1 Source (Mandate and Human Foundation)
1. S11 Intent: cut inquiry handling, tender triage, and PDF quote assembly time by over 70% while keeping humans in control of pricing and client relationships.
2. S12 and S13 Human capabilities: 15 field sales reps (1 per voivodeship, Silesia and Opole combined), 5 sales support specialists, marketing, sales director, and operations leader retain full authority over negotiation, machine selection, and tender risk.
3. S14 Atrophy protection: quarterly manual fallback exercises keep tender-reading and margin-calculation skills sharp.

## 5. S2 Success (Measurable Outcomes and Quality)
1. S21 Outcome: route leads to Pipedrive in under 2 minutes and assemble PDF quotes in under 10 minutes after rep configuration.
2. S24 Quality bar: valid HTTP 200 links and exact price-list figures define good output; any unapproved below-base discount or broken tender link fails quality.
3. S25 Net business target: recover 220 to 300 hours per month and reach 100% pipeline logging in Pipedrive.

## 6. S3 Safety (Boundaries, Access, and Accountability)
1. S31 Named Owner: Operations Leader.
2. S32 Hard constraints: no automatic quote sends without HITL-3, no quotes below base price without Sales Director approval, and no unmasked B2C PII sent to LLMs.
3. S36 Technical vs human gates: JSON schema checks, HTTP 200 link checks, and deterministic base-price checks run before HITL-1, HITL-2, and HITL-3.
4. S38 Least privilege and S39 Input contract: n8n reads only the price-list folder, creates Gmail drafts, and writes scoped Pipedrive deal fields.
5. S3A Retirement criteria: pause or retire automation if monthly routing errors exceed 5% or two pricing incidents occur.

## 7. S4 Steering (Decision Rights and Autonomy Matrix)
The workflow operates at **Human-in-the-Loop** (`human_in_the_loop`). AI and n8n handle pre-filtering, region extraction, Pipedrive deal creation, and draft generation. Sales reps select configurations and margins, the Sales Director approves below-base prices, and the Operations Leader owns the `ai_enabled` switch.

## 8. S5 Switch (Exceptions, Escalations, and Manual Fallback)
1. S51 and S52 Default state: on LLM API timeout (> 30 s) or 4-hour HITL-1 SLA breach, the workflow enters `PAUSE` and alerts Sales Support.
2. S53 Secondary escalation: overdue items escalate to the Operations Leader for manual Pipedrive assignment.
3. S54 Manual fallback: toggling `ai_enabled = false` routes all incoming items directly to Sales Support and Marketing on Google Workspace templates.

## 9. S6 Sharpen (Drift Control and Human Layer Index)
The Operations Leader spot-checks 10% of generated PDFs and rejected tenders weekly (S61) and calibrates Regex/CPV rules monthly with sales (S63). Following *Solve for N, Not for 1*, errors update shared rules rather than single records. Quarterly checks (S66) verify team readiness for Manual Fallback.

## 10. Checkpoint Results: DR (5) & CC (9)
Automated validation (`validate_canvas.py`) passed **14/14** checks (5 DR and 9 CC). Full details live in [05_baseline_record.md](05_baseline_record.md).

## 11. 5-Level ROI Model (McKinsey) and Budget (CapEx / OpEx)
1. Level 5 (Technical): over 98% territory routing accuracy and 0% unapproved quote sends.
2. Level 4 (Adoption): 100% of quotes handled through Pipedrive and n8n within 60 days.
3. Level 3 (Operational): ~80% reduction in tender triage time (44 h to 7 h per month).
4. Level 2 (Strategic): under 30-minute response time on website inquiries.
5. Level 1 (Financial): 220 to 300 team hours saved per month.
6. Budget: one-time CapEx covers 40 to 60 engineering hours (Pipedrive setup, price list consolidation, n8n build, PDF template); monthly OpEx covers Pipedrive seats, EU n8n hosting, and low LLM token usage after Python pre-filtering.

## 12. Bridge to Tier 3 (Configuration) for SDD
1. Target stack: n8n (EU hosting), Pipedrive CRM API, Google Workspace (Gmail + Google Sheets price list), Python Regex/CPV script, and PDF generator.
2. First n8n demo scope: end-to-end flow from webhook/email through `ai_enabled` switch, CPV/AI triage, Pipedrive deal creation, below-base-price gate, and PDF/Gmail draft creation.
3. **Last Human Decision**: production go-live requires sign-off from the Operations Leader and Sales Director after anonymized test runs.
