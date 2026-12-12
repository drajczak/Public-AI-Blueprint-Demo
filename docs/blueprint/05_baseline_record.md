# 05. Baseline Record (Audit Trail and Validation Results)

## 1. Pre-configuration session metadata
1. Project: Nordic Heavy Equipment Sp. z o.o. (NHE), fully anonymized B2B demo.
2. Business and safety owner: Operations Leader.
3. Scope: inbound inquiry routing (web, chat, email, field visits), tender report triage, and PDF quote generation.
4. Record date: 2026-12-12.

## 2. Discovery interview baseline (Phase 0)
1. Team structure: 15 field sales reps (1 per voivodeship, Silesia and Opole combined), 5 sales support specialists (1 per 3 reps), 1 marketing specialist, and 1 sales director.
2. Volumes: 2 quotes per day per rep (~30 quotes/day), ~5 tender reports to verify per day (~2 h/day), 1 tender bid per month (up to 2 business days to prepare), 1 WordPress inquiry per week, and 2 general email inquiries per month.
3. Systems: migrate from custom MySQL CRM to Pipedrive, consolidate scattered Google Workspace price lists, extend existing Python script (Regex and CPV codes), and orchestrate with n8n.
4. Pricing and GDPR rules: catalog price is 10 to 20% above base (minimum) price. Quoting below base price requires Sales Director approval. B2C inquiries collect only first name, email, and voivodeship at intake.

## 3. Automated validation results (`validate_canvas.py`)

Command executed:
```bash
python3 scripts/validate_canvas.py \
  --canvas docs/blueprint/04_canvas_state.json \
  --as-is docs/blueprint/02_process_as_is.bpmn \
  --to-be docs/blueprint/03_process_to_be.bpmn
```

### Deployment Readiness (DR: 5 checks)
1. `[PASS]` DR-1 Foundation & Intent (`S11_intent`, `S21_outcome` populated)
2. `[PASS]` DR-2 Named Accountability (`named_owner` and `S31_named_owner` specified)
3. `[PASS]` DR-3 Safety & Access Scope (`S32_constraints` and `S38_access_scope` defined)
4. `[PASS]` DR-4 Exception & Manual Fallback (`S51_exception_table` and `S54_manual_fallback` defined)
5. `[PASS]` DR-5 Drift & Outcome Monitoring (`S65_drift_monitor` and `S68_business_indicator` defined)

### Cross-Layer Consistency (CC: 9 checks)
1. `[PASS]` CC-1 Human Atrophy vs Human Layer Index
2. `[PASS]` CC-2 Business Target vs Outcome Indicator
3. `[PASS]` CC-3 Quality Bar vs Automated Validation
4. `[PASS]` CC-4 Safety Gates vs Decision Rights
5. `[PASS]` CC-5 High-Risk EU AI Act vs Autonomy
6. `[PASS]` CC-6 Default State & Secondary Escalation
7. `[PASS]` CC-7 Input Contract vs Dependencies
8. `[PASS]` CC-8 BPMN AS-IS & TO-BE Structural Integrity
9. `[PASS]` CC-9 TO-BE BPMN HITL Alignment

Final result: **PASS (14/14)**. No open blockers before Tier 3 (n8n workflow configuration).
