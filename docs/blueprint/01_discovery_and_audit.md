# 01. AI Discovery i Audyt Przedwdrożeniowy (Faza 0)

## 1. Pola inicjalizacyjne projektu

| Pole | Wartość |
|---|---|
| `workflow_name` | Obsługa zapytań ofertowych, przetargów i generowanie ofert B2B (NHE) |
| `named_owner` | Lider Operacyjny (Nordic Heavy Equipment Sp. z o.o.) |
| `industry` | Sprzedaż i produkcja maszyn ciężkich (B2B Industrial Equipment) |
| `deployment_stage` | `new design` |
| `complexity` | `hybrid team` (15 handlowców terenowych, 5 osób wsparcia sprzedaży, marketing, dyrektor handlowy, orkiestracja n8n i agenci AI) |

---

## 2. Wywiad 12 Filarów AI Discovery

### Filar 1. Problem biznesowy i wąskie gardło
Głównym źródłem sprzedaży w Nordic Heavy Equipment (NHE) są wizyty i telefony 15 handlowców terenowych. Zespół traci jednak czas operacyjny w trzech miejscach:
1. Ręczna weryfikacja raportów przetargowych pochłania średnio 2 godziny dziennie (ok. 5 przetargów dziennie), choć firma startuje średnio w 1 przetargu miesięcznie.
2. Ręczne składanie ok. 30 ofert PDF dziennie (po 2 oferty na handlowca) na bazie rozproszonych cenników i draftów w Google Workspace zabiera czas sprzedaży i wsparcia sprzedaży.
3. Ręczne prowadzenie przestarzałego CRM na bazie MySQL powoduje luki w lejku sprzedażowym, a zapytania ze strony WordPress (1/tydzień) i czatu wymagają ręcznego przekazywania przez marketing.

### Filar 2. Mierzalne kryteria sukcesu (KPI)

| Obszar | Stan obecny (AS-IS) | Cel po wdrożeniu (TO-BE) |
|---|---|---|
| Czas weryfikacji raportów przetargowych | ok. 120 min dziennie | poniżej 20 min dziennie (przegląd HITL) |
| Czas przygotowania oferty PDF | ok. 35 do 45 min na ofertę | poniżej 10 min na ofertę (konfiguracja + HITL) |
| Routing zapytań ze strony WWW i e-mail | ręczny przez marketing (godziny lub dni) | automatyczny poniżej 2 min (z powiadomieniem handlowca) |
| Kompletność lejka w CRM | niepełna, brak regularnych aktualizacji | 100% ofert i zapytań rejestrowanych automatycznie w Pipedrive |

### Filar 3. Stan, struktura i dostępność danych
Dane produktowe, cenniki (cena katalogowa wyższa o 10 do 20% od ceny bazowej/minimalnej), zasady marży oraz robocze szablony PDF znajdują się w rozproszonych plikach na Google Workspace. Formularz i czat działają na WordPressie. Raporty przetargowe spływają na skrzynkę e-mail z platform przetargowych i są częściowo filtrowane przez istniejący skrypt Python (Regex i kody CPV).

Obecny, autorski CRM na bazie MySQL nie ma stabilnego API i utrudnia automatyzację. W ramach projektu rekomendowana jest migracja lejka sprzedażowego do prostego, komercyjnego systemu **Pipedrive**, który ma natywną integrację z Google Workspace, obsługę lejka B2B oraz oficjalny moduł w n8n.

### Filar 4. Wolumeny transakcyjne i zmienność
1. Oferty handlowe: średnio 2 oferty dziennie na handlowca, czyli ok. 30 ofert dziennie i ok. 600 do 660 ofert miesięcznie.
2. Przetargi: średnio 5 raportów do weryfikacji dziennie (ok. 100 do 110 miesięcznie). Wytypowany przetarg (średnio 1 w miesiącu) wymaga do 2 dni roboczych na kompletne przygotowanie dokumentacji.
3. Zapytania ze strony WWW: średnio 1 zapytanie tygodniowo (ok. 4 miesięcznie).
4. Zapytania na ogólny adres e-mail: średnio 2 zapytania miesięcznie.

### Filar 5. Tolerancja błędu i koszt pomyłki
Błąd cenowy poniżej ceny bazowej (minimalnej) bez zgody dyrektora handlowego bezpośrednio obniża marżę spółki. Błędna konfiguracja maszyny, nieaktualny link przetargowy lub wysłanie niezweryfikowanego pliku PDF do klienta grożą utratą kontraktu i reputacji. Z tego powodu żadna wiadomość ani wycena nie może wyjść do klienta bez akceptacji człowieka.

### Filar 6. Wymogi nadzoru ludzkiego (HITL)
Proces zawiera trzy obowiązkowe bramki Human-in-the-Loop:
1. HITL-1 (Triage przetargów): człowiek sprawdza wyselekcjonowane przez Python i AI przetargi (poprawność linków i dopasowanie CPV) przed wysłaniem ich do handlowców regionalnych.
2. HITL-2 (Konfiguracja i cena): handlowiec dobiera konfigurację maszyny i marżę. Gdy cena spada poniżej ceny bazowej (minimalnej), system wymusza akceptację Dyrektora Handlowego.
3. HITL-3 (Wysyłka oferty): handlowiec zatwierdza wygenerowany dokument PDF oraz szkic wiadomości e-mail przed wysłaniem do klienta.

### Filar 7. Integracje i protokoły
Orkiestrator n8n łączy następujące systemy:
1. WordPress (webhook z formularza i czatu).
2. Google Workspace / Gmail API (odbiór raportów przetargowych i zapytań, tworzenie szkiców e-mail, odczyt ustrukturyzowanych cenników w Google Sheets/Drive).
3. Istniejący skrypt Python (filtracja Regex + kody CPV) wywoływany jako krok wstępny przed klasyfikacją AI.
4. Pipedrive REST API i webhooki (automatyczne zakładanie szans sprzedaży, przypisanie do województwa i aktualizacja etapów lejka).
5. Generator PDF (renderowanie oferty z ujednoliconego szablonu HTML/Google Docs).

### Filar 8. Ograniczenia prawne i regulacyjne
1. RODO (minimalizacja danych): dla firm B2B system przetwarza nazwę firmy, numer NIP i służbowy adres e-mail. Dla zapytań od osób prywatnych (B2C) na etapie wstępnego routingu pobieramy wyłącznie imię, adres e-mail oraz województwo (bez pełnego adresu zamieszkania do momentu zawarcia umowy). Dane osobowe są maskowane przed wysłaniem treści zapytania do modelu językowego.
2. EU AI Act: system wspiera wewnętrzne procesy sprzedaży B2B i nie podejmuje autonomicznych decyzji wywołujących skutki prawne wobec osób fizycznych. Klasyfikacja ryzyka to poziom ograniczony/minimalny z obowiązkowym nadzorem człowieka.
3. ISO/IEC 42001: każde wywołanie modelu, decyzja cenowa poniżej ceny bazowej oraz akceptacja HITL trafiają do rejestru zdarzeń z oznaczeniem czasu i właściciela.

### Filar 9. Gotowość organizacyjna i obawy zespołu
Zespół tworzy 15 handlowców terenowych (po jednym na województwo, z wyjątkiem połączonych województw śląskiego i opolskiego), 5 pracowników wsparcia sprzedaży (jeden na trzech handlowców), osoba z marketingu oraz dyrektor handlowy. Automatyzacja przejmuje zadania powtarzalne (przepisywanie do CRM, wstępne sortowanie przetargów, składanie PDF), ale nie zastępuje relacji handlowych ani wyceny merytorycznej. Chroni to kluczowe kompetencje zespołu przed zanikiem.

### Filar 10. Preferencje architektoniczne
Wszystkie komponenty (n8n, Pipedrive, Google Workspace, dostawca LLM z opcją braku trenowania na danych) muszą działać w regionie Unii Europejskiej zgodnie z RODO.

### Filar 11. Procedury awaryjne i fail-safe
System posiada globalny przełącznik `ai_enabled`. Po ustawieniu `ai_enabled = false` lub przy awarii API modelu językowego proces przechodzi na ścieżkę Manual Fallback: zapytania i raporty przetargowe trafiają bezpośrednio do kolejki Wsparcia Sprzedaży i Marketingu, a oferty powstają z ujednoliconego szablonu w Google Workspace.

### Filar 12. Docelowy model właścicielski
1. Właściciel biznesowy i bezpieczeństwa: Lider Operacyjny.
2. Właściciel akceptacji cen poniżej bazowej: Dyrektor Handlowy.
3. Właściciel techniczny (utrzymanie n8n, Pipedrive i szablonów): Administrator IT / Automatyzacji.

---

## 3. Macierz Wpływu i Wykonalności

| Inicjatywa | Wpływ biznesowy | Wykonalność techniczna | Decyzja |
|---|---|---|---|
| Automatyczny triage przetargów (Regex/CPV + AI + HITL) | Wysoki | Wysoka | Quick Win (wdrożenie w MVP) |
| Routing zapytań WWW/e-mail do Pipedrive wg województwa | Średni | Wysoka | Quick Win (wdrożenie w MVP) |
| Generator ofert PDF z bramką marży i HITL | Bardzo wysoki | Wysoka | Quick Win (wdrożenie w MVP) |
| Centralizacja cenników z Google Workspace do jednej bazy | Wysoki | Średnia | Warunek wstępny przed generatorem PDF |
| Asystent AI do 2-dniowej dokumentacji przetargowej | Wysoki | Niska / Średnia | Strategic Bet (faza 2 po wdrożeniu MVP) |

---

## 4. Klasyfikacja Ryzyka (EU AI Act & ISO/IEC 42001)

System otrzymuje klasyfikację **ograniczonego ryzyka (Limited Risk)** według EU AI Act. Narzędzie służy do kategoryzacji zapytań B2B, streszczania przetargów i składania roboczych ofert PDF. Człowiek zachowuje pełną kontrolę nad konfiguracją maszyny, marżą oraz wysłaniem każdej wiadomości do klienta. Wszystkie etapy spełniają wymogi przejrzystości i rozliczalności normy ISO/IEC 42001.

---

## 5. 5-Poziomowy Model ROI (McKinsey QuantumBlack) i Budżet

| Poziom ROI | Metryka | Szacowana wartość / cel |
|---|---|---|
| Poziom 1 (Wpływ finansowy) | Oszczędność czasu pracy zespołu i ochrona marży | Odzyskanie ok. 220 do 300 roboczogodzin miesięcznie w sprzedaży i wsparciu |
| Poziom 2 (Wyniki strategiczne) | Czas odpowiedzi do klienta (Lead Response Time) | Skrócenie czasu odpowiedzi na zapytanie z kilkunastu godzin do poniżej 30 minut |
| Poziom 3 (KPI operacyjne) | Czas weryfikacji przetargów i składania ofert | Redukcja triage przetargów o ok. 80% (z 44 h do ok. 7 h miesięcznie) |
| Poziom 4 (Adopcja użytkowników) | Użycie nowego lejka w Pipedrive | 100% ofert generowanych i logowanych przez nowy proces w ciągu 60 dni |
| Poziom 5 (Wydajność techniczna) | Skuteczność walidacji linków i dokładność routingu | Powyżej 98% poprawnych przypisań terytorialnych i 0% wysłanych ofert bez HITL |

### Szacunek kosztów (CapEx i OpEx)
1. CapEx (jednorazowe wdrożenie): konfiguracja Pipedrive i migracja danych z MySQL, uporządkowanie cenników w Google Workspace, budowa i testy workflow n8n oraz szablonu PDF (szacunek: 40 do 60 godzin prac inżynierskich).
2. OpEx (miesięczne utrzymanie): licencje Pipedrive dla zespołu (ok. 20 użytkowników), hosting n8n w UE, koszty API modeli LLM przy ok. 750 przebiegach miesięcznie (niski koszt tokenów dzięki wstępnej filtracji Regex/CPV w Pythonie) oraz czas pracy zespołu na bramkach HITL.

---

## 6. Lustrzane diagramy procesów (Mermaid)

### Proces obecny (AS-IS)

```mermaid
flowchart TD
    A["Wpłynięcie zapytania (WWW, e-mail, czat) lub raportu przetargowego"] --> B{"Jaki kanał?"}
    B -->|"WWW / Czat"| C["Marketing odbiera i ręcznie przekazuje do handlowca"]
    B -->|"Przetarg (e-mail)"| D["Skrypt Python filtruje Regex/CPV, potem ręczna weryfikacja (2 h/dzień)"]
    B -->|"Wizyta / Telefon / E-mail"| E["Handlowiec ręcznie rejestruje szansę w CRM MySQL"]
    C --> E
    D -->|"Wytypowany (1/mies.)"| F["Przygotowanie dokumentacji przetargowej (do 2 dni)"]
    D -->|"Odrzucony"| Z1["Koniec"]
    E --> G["Handlowiec lub Wsparcie szuka cen na Google Workspace i składa draft PDF"]
    G --> H{"Cena poniżej bazowej?"}
    H -->|"Tak"| I["Akceptacja Dyrektora Handlowego"]
    H -->|"Nie"| J["Handlowiec wysyła ofertę PDF mailem"]
    I --> J
    J --> K["Ręczna aktualizacja CRM MySQL"]
    K --> Z2["Koniec"]
```

### Proces docelowy (TO-BE)

```mermaid
flowchart TD
    S["Start: Zapytanie lub raport przetargowy"] --> KS{"Czy ai_enabled = true?"}
    KS -->|"Nie (Manual Fallback)"| MF["Kolejka ręczna: Wsparcie Sprzedaży i Marketing"]
    KS -->|"Tak"| R{"Typ wejścia"}
    R -->|"WWW / E-mail"| P1["n8n: Ekstrakcja (minimalizacja PII) i routing po województwie do Pipedrive"]
    R -->|"Przetarg"| P2["Python (Regex/CPV) + AI: Klasyfikacja i sprawdzenie linków"]
    P2 --> H1["HITL-1: Weryfikacja przetargu i linków przed wysyłką do handlowca"]
    H1 -->|"Odrzucony"| E1["Archiwum w Pipedrive"]
    H1 -->|"Zatwierdzony"| P1
    P1 --> H2["HITL-2: Handlowiec dobiera konfigurację maszyny i marżę"]
    H2 --> G1{"Cena poniżej bazowej?"}
    G1 -->|"Tak"| DH["Akceptacja Dyrektora Handlowego w Pipedrive / Slack / Mail"]
    G1 -->|"Nie"| PDF["n8n: Generowanie oferty PDF + szkic maila"]
    DH -->|"Zatwierdzona"| PDF
    DH -->|"Odrzucona"| H2
    PDF --> H3["HITL-3: Handlowiec zatwierdza PDF i wysyła maila do klienta"]
    H3 --> CRM["Automatyczna aktualizacja lejka w Pipedrive"]
    CRM --> E2["Koniec"]
```
