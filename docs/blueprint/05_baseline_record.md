# 05. Baseline Record (Audit Trail i Wyniki Walidacji)

## 1. Metadane sesji przedwdrożeniowej
1. Projekt: Nordic Heavy Equipment Sp. z o.o. (NHE), w pełni zanonimizowane demo B2B.
2. Właściciel biznesowy i bezpieczeństwa: Lider Operacyjny.
3. Zakres: obsługa zapytań ofertowych (WWW, czat, e-mail, wizyty), triage raportów przetargowych oraz generowanie ofert PDF.
4. Data utworzenia zapisu: 2026-12-12.

## 2. Podsumowanie danych zebranych w wywiadzie (Faza 0)
1. Struktura zespołu: 15 handlowców terenowych (po 1 na województwo, śląskie i opolskie połączone), 5 pracowników wsparcia sprzedaży (1 na 3 handlowców), osoba w dziale marketingu oraz dyrektor handlowy.
2. Wolumeny: średnio 2 oferty dziennie na handlowca (ok. 30 ofert dziennie), ok. 5 przetargów dziennie do weryfikacji (ok. 2 h dziennie), 1 przetarg realizowany miesięcznie (do 2 dni roboczych na przygotowanie), 1 zapytanie z WordPressa tygodniowo, 2 zapytania e-mail miesięcznie.
3. Systemy obecne i docelowe: migracja z autorskiego CRM na bazie MySQL do Pipedrive, uporządkowanie cenników z Google Workspace, utrzymanie i rozbudowa skryptu Python (Regex + kody CPV), orkiestracja w n8n.
4. Reguły cenowe i RODO: cena katalogowa jest o 10 do 20% wyższa od ceny bazowej (minimalnej). Zejście poniżej ceny bazowej wymaga zgody Dyrektora Handlowego. Dla klientów B2C pobieramy wyłącznie imię, e-mail i województwo na etapie zapytania.

## 3. Wyniki automatycznej walidacji (`validate_canvas.py`)

Polecenie uruchomienia:
```bash
python3 scripts/validate_canvas.py \
  --canvas docs/blueprint/04_canvas_state.json \
  --as-is docs/blueprint/02_process_as_is.bpmn \
  --to-be docs/blueprint/03_process_to_be.bpmn
```

### Deployment Readiness (DR: 5 testów)
1. `[PASS]` DR-1 Foundation & Intent (`S11_intent`, `S21_outcome` kompletne)
2. `[PASS]` DR-2 Named Accountability (`named_owner` i `S31_named_owner` zdefiniowane)
3. `[PASS]` DR-3 Safety & Access Scope (`S32_constraints` i `S38_access_scope` zdefiniowane)
4. `[PASS]` DR-4 Exception & Manual Fallback (`S51_exception_table` i `S54_manual_fallback` zdefiniowane)
5. `[PASS]` DR-5 Drift & Outcome Monitoring (`S65_drift_monitor` i `S68_business_indicator` zdefiniowane)

### Cross-Layer Consistency (CC: 9 testów)
1. `[PASS]` CC-1 Human Atrophy vs Human Layer Index
2. `[PASS]` CC-2 Business Target vs Outcome Indicator
3. `[PASS]` CC-3 Quality Bar vs Automated Validation
4. `[PASS]` CC-4 Safety Gates vs Decision Rights
5. `[PASS]` CC-5 High-Risk EU AI Act vs Autonomy
6. `[PASS]` CC-6 Default State & Secondary Escalation
7. `[PASS]` CC-7 Input Contract vs Dependencies
8. `[PASS]` CC-8 BPMN AS-IS & TO-BE Structural Integrity
9. `[PASS]` CC-9 TO-BE BPMN HITL Alignment

Wynik końcowy: **PASS (14/14)**. Brak otwartych błędów krytycznych przed przejściem do Tier 3 (konfiguracja workflow n8n).
