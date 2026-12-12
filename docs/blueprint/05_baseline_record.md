# 05. Baseline Record (Audit Trail and Validation Results)

## 1. Pre-configuration session metadata
1. Project: Nordic Heavy Equipment Sp. z o.o. (NHE, fictional company), anonymized B2B demo.
2. Business and safety owner: Operations Leader.
3. Scope: inbound inquiry routing (web, chat, email), field-visit Pipedrive quotes, tender report triage, and quote draft generation.
4. Record date: 2026-12-12.

## 2. Discovery interview baseline (Phase 0)
1. Team structure: 23 operational staff (15 field sales reps, 5 sales support specialists, 1 marketing specialist, 1 sales director, 1 operations leader), plus IT/Automation Admin.
2. Volumes: ~30 quotes/day (~660/month), ~5 tender reports/day (~110/month), 1 tender bid/month (up to 2 business days), 1 WordPress inquiry/week (~4/month), 2 email inquiries/month (~776 total runs/month).
3. Systems: automate Pipedrive CRM pipeline updates, centralize price lists in Google Sheets, extend Python Regex/CPV script, and orchestrate with n8n.
4. Pricing and GDPR rules: catalog price is 10 to 20% above Google Sheets base (minimum) price. Quoting below base price requires Sales Director Send-and-Wait approval. B2C inquiries collect only first name, email, and voivodeship at intake; NIP and emails are masked before LLM calls.

## 3. Automated cross-layer validation (`scripts/validate_canvas.py`)

> **Scope note:** `validate_canvas.py` runs 5 Deployment Readiness (DR) checks and 10 Cross-Layer Consistency (CC) checks across `04_canvas_state.json`, BPMN 2.0 XML (`BPMNDI`, `timerEventDefinition`, `errorEventDefinition`, `userTask` coverage), and the exported n8n workflow JSON (`sendAndWait` HITL nodes, filtered Google Sheets lookup, fail-closed `ai_enabled` switch). It is a static pre-deployment check, not a live runtime execution test.

Command executed:
```bash
python3 scripts/validate_canvas.py \
  --canvas docs/blueprint/04_canvas_state.json \
  --as-is docs/blueprint/02_process_as_is.bpmn \
  --to-be docs/blueprint/03_process_to_be.bpmn \
  --n8n workflows/n8n/nhe_rfq_and_tender_orchestration.json
```

### Deployment Readiness (DR: 5 checks)
1. `[PASS]` DR-1 Foundation & Intent (`S11_intent`, `S21_outcome` populated)
2. `[PASS]` DR-2 Named Accountability (`named_owner` and `S31_named_owner` specified)
3. `[PASS]` DR-3 Safety & Access Scope (`S32_constraints` and `S38_access_scope` defined)
4. `[PASS]` DR-4 Exception & Manual Fallback (`S51_exception_table` and `S54_manual_fallback` defined)
5. `[PASS]` DR-5 Drift & Outcome Monitoring (`S65_drift_monitor` and `S68_business_indicator` defined)

### Cross-Layer Consistency (CC: 10 checks)
1. `[PASS]` CC-1 Human Atrophy vs Human Layer Index
2. `[PASS]` CC-2 Business Target vs Outcome Indicator
3. `[PASS]` CC-3 Quality Bar vs Automated Validation
4. `[PASS]` CC-4 Safety Gates vs Decision Rights
5. `[PASS]` CC-5 High-Risk EU AI Act vs Autonomy
6. `[PASS]` CC-6 Default State & Secondary Escalation
7. `[PASS]` CC-7 Input Contract vs Dependencies
8. `[PASS]` CC-8 BPMN Structural, BPMNDI & Boundary Integrity
9. `[PASS]` CC-9 TO-BE BPMN HITL Gate Coverage
10. `[PASS]` CC-10 n8n HITL Send-and-Wait, Price Sheet, Timeout Escalation & Fail-Closed Parity

Final result: **PASS (15/15)**.
