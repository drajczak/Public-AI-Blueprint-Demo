# Governance Report: Obsługa zapytań ofertowych, przetargów i generowanie ofert B2B (NHE)

Właściciel (Named Owner): Lider Operacyjny (Nordic Heavy Equipment Sp. z o.o.)  
Branża: Sprzedaż i produkcja maszyn ciężkich (B2B Industrial Equipment)  
Etap wdrożenia: `new design` | Złożoność: `hybrid team`  
Ryzyko EU AI Act: `limited` | Autonomia (S4): `human_in_the_loop`

---

## 1. Streszczenie wykonawcze (Executive Summary)
Nordic Heavy Equipment (NHE) traci ponad 200 roboczogodzin miesięcznie na ręczną weryfikację raportów przetargowych (ok. 2 h dziennie), ręczne składanie ok. 30 ofert PDF dziennie z rozproszonych arkuszy Google Workspace oraz ręczne przepisywanie danych do przestarzałego CRM na bazie MySQL.

Projekt zakłada wdrożenie orkiestracji w n8n, migrację lejka do Pipedrive CRM, rozbudowę istniejącego skryptu Python (Regex i kody CPV) o klasyfikację AI oraz wprowadzenie trzech obowiązkowych bramek Human-in-the-Loop (HITL). Szacowany zwrot z inwestycji opiera się na odzyskaniu 220 do 300 roboczogodzin miesięcznie i pełnej ochronie marży poniżej ceny bazowej.

## 2. Podsumowanie Discovery i Audytu (12 Filarów)
Szczegółowy wywiad znajduje się w [01_discovery_and_audit.md](01_discovery_and_audit.md). Kluczowe ustalenia:
1. Dane wejściowe obejmują formularz i czat WordPress (1/tydzień), e-mail ogólny (2/miesiąc), raporty przetargowe (5/dzień) oraz wizyty 15 handlowców terenowych (ok. 30 ofert/dzień).
2. Cenniki zawierają cenę katalogową (+10 do 20%) i cenę bazową (minimalną), a ich centralizacja w Google Workspace jest warunkiem uruchomienia generatora PDF.
3. Zgodność z RODO zapewnia minimalizacja danych dla osób prywatnych (imię, e-mail i województwo bez pełnego adresu na etapie zapytania) oraz maskowanie PII przed wywołaniem modelu LLM w UE.
4. Klasyfikacja EU AI Act to ryzyko ograniczone (`limited`), z pełnym rejestrem decyzji zgodnym z ISO/IEC 42001.

## 3. Architektura procesu: AS-IS vs TO-BE (BPMN 2.0)
1. Mapa AS-IS ([02_process_as_is.bpmn](02_process_as_is.bpmn)) ujawnia wąskie gardła w ręcznym przekazywaniu leadów przez marketing, 2-godzinnym przeglądzie 5 przetargów dziennie oraz ręcznym składaniu draftów PDF.
2. Mapa TO-BE ([03_process_to_be.bpmn](03_process_to_be.bpmn)) rozdziela odpowiedzialność na trzy tory: Człowiek, Agent AI i Orkiestracja (n8n) oraz Systemy i Narzędzia (Pipedrive, Google Workspace, Generator PDF, Skrypt CPV).
3. Diagram TO-BE zawiera bramkę awaryjną `ai_enabled = false` (Manual Fallback), zdarzenia brzegowe błędu API i przekroczenia SLA (4 h) oraz trzy jawne zadania `userTask` dla bramek HITL.

## 4. Tier 1 Foundation: S1 Source (Mandat i Ludzki Fundament)
1. S11 Intencja: skrócić czas obsługi zapytań, triage przetargów i składania ofert PDF o ponad 70%, utrzymując kontrolę człowieka nad ceną i relacją z klientem.
2. S12 i S13 Zdolności ludzkie: 15 handlowców terenowych (po jednym na województwo, śląskie i opolskie połączone), 5 osób wsparcia sprzedaży, marketing, dyrektor handlowy i lider operacyjny zachowują pełne prawa do negocjacji, doboru maszyn i oceny przetargów.
3. S14 Ochrona przed zanikiem umiejętności (*atrophy*): zespół regularnie weryfikuje przetargi w trybie ręcznym oraz kontroluje konfiguracje maszyn, aby nie polegać bezkrytycznie na podsumowaniach AI.

## 5. S2 Success (Mierzalne rezultaty i jakość)
1. S21 Rezultat: routing zapytań do Pipedrive w poniżej 2 minut oraz przygotowanie oferty PDF w poniżej 10 minut po konfiguracji przez handlowca.
2. S24 Przykłady jakości (Good/Bad): poprawne linki HTTP 200 i zgodność ceny z cennikiem oznaczają wynik poprawny; wysłanie oferty poniżej ceny bazowej bez zgody dyrektora lub wysłanie niedziałającego linku jest niedopuszczalne.
3. S25 Cel biznesowy netto: odzyskanie 220 do 300 roboczogodzin miesięcznie i 100% kompletności lejka sprzedażowego w Pipedrive.

## 6. S3 Safety (Granice, uprawnienia i rozliczalność)
1. S31 Właściciel: Lider Operacyjny.
2. S32 Twarde zakazy: brak automatycznej wysyłki ofert do klienta, brak zniżek poniżej ceny bazowej bez zgody Dyrektora Handlowego, brak wysyłki pełnych danych B2C do modeli LLM.
3. S36 Bramki techniczne vs HITL: walidacja schematu JSON, sprawdzanie HTTP 200 linków i twardy test ceny bazowej działają deterministycznie przed bramkami HITL-1, HITL-2 i HITL-3.
4. S38 Least Privilege i S39 Input Contract: n8n korzysta wyłącznie z odczytu folderu cenników, szkiców Gmail i dedykowanych pól w Pipedrive.
5. S3A Kryteria wycofania: przekroczenie 5% błędnych przypisań województw w miesiącu lub dwa incydenty cenowe uruchamiają wycofanie do trybu ręcznego.

## 7. S4 Steering (Prawa decyzyjne i Macierz Autonomii)
Proces działa na poziomie **Human-in-the-Loop** (`human_in_the_loop`). AI i n8n odpowiadają za filtrację, routing, tworzenie szans w Pipedrive i generowanie szkicu PDF. Handlowiec wybiera konfigurację maszyny i marżę, Dyrektor Handlowy zatwierdza zejście poniżej ceny bazowej, a Lider Operacyjny zarządza flagą `ai_enabled` i eskalacjami.

## 8. S5 Switch (Wyjątki, eskalacje i Manual Fallback)
1. S51 i S52 Stan domyślny: przy błędzie API LLM (> 30 s) lub przekroczeniu SLA (4 h) na HITL-1 system przyjmuje stan `PAUSE` i powiadamia Wsparcie Sprzedaży.
2. S53 Wtórna eskalacja: po przekroczeniu SLA sprawa trafia do Lidera Operacyjnego, który ręcznie przypisuje szansę w Pipedrive.
3. S54 Manual Fallback: przełączenie `ai_enabled = false` kieruje wszystkie zapytania bezpośrednio do kolejki ręcznej Wsparcia Sprzedaży i Marketingu na szablonach Google Workspace.

## 9. S6 Sharpen (Kontrola dryfu i Human Layer Index)
Lider Operacyjny prowadzi cotygodniowe przeglądy 10% losowych ofert (S61) oraz miesięczną kalibrację kodów CPV i słów Regex z zespołem sprzedaży (S63). Zgodnie z zasadą *Solve for N, Not for 1* każdy wykryty błąd skutkuje poprawą reguł w cenniku lub słowniku województw. Kwartalny audyt (S66) potwierdza gotowość zespołu do pracy w trybie awaryjnym.

## 10. Wyniki Checkpointów: DR (5) & CC (9)
Walidacja automatyczna (`validate_canvas.py`) zakończyła się wynikiem **14/14 PASS** (5 testów DR i 9 testów CC). Pełny zapis znajduje się w [05_baseline_record.md](05_baseline_record.md).

## 11. Model ROI (McKinsey 5 Poziomów) i Budżet (CapEx / OpEx)
1. Poziom 5 (Techniczny): ponad 98% trafności przypisań województw i 0% ofert wysłanych bez HITL.
2. Poziom 4 (Adopcja): 100% ofert obsługiwanych przez Pipedrive i n8n w ciągu 60 dni.
3. Poziom 3 (Operacyjny): redukcja czasu triage przetargów o ok. 80% (z 44 h do 7 h miesięcznie).
4. Poziom 2 (Strategiczny): odpowiedź na zapytanie ze strony WWW poniżej 30 minut.
5. Poziom 1 (Finansowy): oszczędność 220 do 300 roboczogodzin miesięcznie.
6. Budżet: jednorazowy CapEx obejmuje 40 do 60 h prac wdrożeniowych (Pipedrive, cenniki, n8n, szablon PDF); miesięczny OpEx to licencje Pipedrive, hosting n8n w UE oraz niski koszt API LLM dzięki wstępnej filtracji w Pythonie.

## 12. Most do Tier 3 (Configuration) — Wytyczne dla SDD
1. Stos technologiczny dla Tier 3: n8n (orkiestracja w UE), Pipedrive CRM (API), Google Workspace (Gmail + Google Sheets cennik), skrypt Python (Regex/CPV), generator PDF.
2. Zakres pierwszego workflow demo w n8n (`PABD-103`): pełna ścieżka od webhooka/e-maila przez przełącznik `ai_enabled`, klasyfikację i walidację linków, zapis w Pipedrive, bramkę akceptacji ceny poniżej bazowej aż po szkic PDF i powiadomienie HITL.
3. Zasada **Last Human Decision**: wdrożenie produkcyjne wymaga podpisu Lidera Operacyjnego i Dyrektora Handlowego po testach na danych zanonimizowanych.
