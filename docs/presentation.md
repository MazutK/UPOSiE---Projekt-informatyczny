# Scenariusz prezentacji i demonstracji systemu (Lab 8)

**Projekt:** Optymalizator ogrzewania elektrycznego przy zmiennych cenach energii  
**Wersja:** `v1.0.2` (kod aplikacji jak w `v1.0.0` @ `9de537d`; `v1.0.1` @ `9c05540` i `v1.0.2` to poprawki dokumentacji i slajdów; commit taga i wynik odtworzenia w opisie GitHub Release `v1.0.2`)  
**Autor scenariusza:** Sebastian Rączka  
**Obserwator próby / pomiar czasu:** Sebastian Król  
**Czas wystąpienia:** limit 7 minut (wynik próby generalnej: **6 min 20 s**)  
**Slajdy:** `presentation/slides.pdf` / `presentation/slides.pptx` (23 slajdy PPTX: 12 slajdów prezentacji głównej + 11 slajdów zapasowych na dyskusję)  

---

## 1. Informacje ogólne i przygotowanie stanowiska

1. **Aplikacja:**
   - Dostępna w kontenerze Docker: [http://localhost:8080](http://localhost:8080)
   - Tryb lokalny (deweloperski): [http://localhost:5173](http://localhost:5173) (FastAPI na porcie 8000)
2. **Wymagania techniczne przed uruchomieniem:**
   - Uruchomiony kontener: `docker compose up --build`
   - Otwarta przeglądarka internetowa w trybie pełnoekranowym na stronie głównej aplikacji.
   - Otwarty terminal w katalogu repozytorium z aktywnym środowiskiem `.venv` do szybkiej demonstracji CLI i odporności na błędy (Krok 6).
   - Wyczyszczony stan aplikacji (brak wymuszeń, domyślne pasmo komfortu: $T_{min}=21{,}0$ °C, $T_{max}=22{,}5$ °C, $T_{start}=21{,}8$ °C).

---

## 2. Podział ról i harmonogram minutowy (limit 7 min)

| Czas | Slajdy / Ekran | Kto mówi | Treść wystąpienia |
|---|---|---|---|
| **0:00 – 1:30** | Slajdy 1–3 | Karol, Kacper, Seba R. | **Wprowadzenie i dane:** problem decyzyjny termostatów przy cenach dynamicznych, zespół projektowy, wersja `v1.0.2`, publiczne źródła danych (ceny RCE z PSE + pogoda z Open-Meteo, 24 h, MD5 `729ecf79…`, ceny 0,50–1,42 zł/kWh). |
| **1:30 – 3:00** | Slajdy 4–6 | Seba Rączka, Karol | **Metoda i architektura:** wariant bazowy (termostat z histerezą) vs Programowanie Dynamiczne (DP, 24 etapy, minimalizacja dyskomfortu i kosztu), wyniki doby bazowej (5,35 zł vs 11,15 zł, −52%), architektura trójwarstwowa i decyzja ADR-001 (pliki CSV/JSON z MD5 zamiast bazy danych). |
| **3:00 – 3:45** | Slajdy 7–9 | Oskar, Patryk | **Plan demo i jakość:** zapowiedź kroków demonstracji (slajd 7), odporność na błędne dane i brak fałszywych planów za 0 zł (slajd 8), weryfikacja jakości (slajd 9: 128 testów passed, w tym w GitHub Actions CI, 40/40 miar zgodnych z Lab 4, czas obliczeń 0,0033–0,0046 s $\le 1$ s), płynne przełączenie ekranu na Live Demo w przeglądarce. |
| **3:45 – 5:45** | Przeglądarka (GUI) | Seba Rączka, Patryk, Kacper | **Demonstracja na żywo (Kroki 1–5):** scenariusz wzorcowy ze szczytem cenowym (`doba_szczyt_wieczorny`, DP 8,63 zł vs termostat 22,55 zł, −61,7%), interaktywne wymuszenie (18:00 = ON), eksport planu do CSV, pobranie doby z sieci oraz analiza wrażliwości dla 4 metod. |
| **5:45 – 6:30** | Terminal + Slajdy 10–11 | Seba Rączka, Oskar | **Odporność CLI i podsumowanie:** przypadek błędny w CLI (odrzucenie uszkodzonej doby z kodem 1 i wartości NaN), podsumowanie spełnienia wymagań funkcjonalnych/niefunkcjonalnych (slajd 10) oraz rzetelne wnioski i ograniczenia projektu (slajd 11: jedna doba, model 1 domu, otwarte błędy B2 i B7). |
| **6:30 – 7:00** | Slajd 12 | Wszyscy | **Wkład zespołu i otwarcie dyskusji:** przedstawienie wkładu każdego członka zespołu (slajd 12: Zespół, odwołanie do PR-ów i raportu §8.1) oraz przejście do pytań (slajdy zapasowe 13–23). |

---

## 3. Przebieg demonstracji na żywo krok po kroku (Live Demo)

### Krok 1: Scenariusz wzorcowy ze szczytem cenowym (`doba_szczyt_wieczorny`)
* **Działanie:** W lewym panelu GUI w polu „Wybierz scenariusz” wybieramy `doba_szczyt_wieczorny`.
* **Ustawienia:** $T_{min} = 21{,}0$ °C, $T_{max} = 22{,}5$ °C, $T_{start} = 21{,}8$ °C.
* **Komentarz do publiczności:**
  * Wskazujemy wykres cen energii i harmonogram załączeń pieca: klasyczny termostat załącza grzałkę w godzinach 17:00–21:00, czyli w najdroższym szczycie popołudniowo-wieczornym (ceny do 2,15 zł/kWh). Ze względu na 2-godzinne opóźnienie instalacji termostat dopuszcza aż 5 godzin chłodu (spadek do 20,65 °C).
  * Plan DP akumuluje ciepło w budynku przed szczytem (w tanich godzinach 0–6 i 10–13) i całkowicie wyłącza piec w drogich godzinach wieczornych, obniżając rachunek o ponad 60% i gwarantując pełen komfort cieplny (0 h poniżej $T_{min}$).
* **Oczekiwany wynik na ekranie:** Koszt DP: **8,63 zł** vs termostat: **22,55 zł**; energia: 16,5 kWh (11 h) vs 24,0 kWh (16 h); godziny poniżej $T_{min}$: **0 h vs 5 h**; oszczędność: **13,92 zł (61,7%)**.

### Krok 2: Interaktywne wymuszenia godzinowe (Overrides)
* **Działanie:** W sekcji „Wymuszenia godzin” klikamy godzinę **18:00**, przestawiając stan z AUTO na **ON (1)**.
* **Komentarz do publiczności:**
  * Pokazujemy natychmiastową reakcję interfejsu (czas obliczeń silnika to poniżej 5 ms).
  * Koszt energii dla DP rośnie z 8,63 zł do **10,95 zł** (wzrost o 2,32 zł), ponieważ wymusiliśmy pracę pieca w droższej godzinie szczytu (2,10 zł/kWh).
  * Zwracamy uwagę na komunikat (usprawnienie Z-05): termostat nie obsługuje wymuszeń użytkownika, więc jego plan pozostaje referencyjny (22,55 zł).
  * Klikamy **„Wyczyść wymuszenia”**, powracając do czystego optimum (8,63 zł).

### Krok 3: Eksport planu do pliku CSV
* **Działanie:** Klikamy przycisk **„Pobierz plan godzinowy (CSV)”**.
* **Oczekiwany wynik:** Przeglądarka pobiera plik CSV z nazwą zawierającą scenariusz, pasmo, temperaturę startową i datę eksportu (Z-10), np. `plan_grzania_doba_szczyt_wieczorny_tmin21.0_tmax22.5_tstart21.8_RRRR-MM-DD.csv`.
* **Komentarz:** Plik zawiera 24 wiersze z kompletem danych godzinowych: cenę, temperaturę zewnętrzną, nasłonecznienie oraz stany i temperatury obu wariantów.

### Krok 4: Pobranie danych publicznych live (`doba_live`)
* **Działanie:** W karcie „Dane publiczne (PSE + Open-Meteo)” klikamy przycisk **„Pobierz dobę”**.
* **Co dzieje się w systemie:** Usługa API odpytuje serwery PSE (ceny RCE) i Open-Meteo (temperatura, nasłonecznienie), składa 24 kolejne godziny doby i atomowo zapisuje plik w cache lokalnym.
* **Komentarz do publiczności:**
  * Zwracamy uwagę na etykietę źródła danych (`live_api` w przypadku połączenia sieciowego lub `offline_sample` przy pracy bez internetu w środowisku deweloperskim).
  * System natychmiast przelicza optymalny plan dla rzeczywistej doby rynkowej.

### Krok 5: Tabela porównawcza i analiza wrażliwości (Sensitivity Analysis)
* **Działanie:** Przewijamy stronę w dół do sekcji tabeli metod i analizy wrażliwości.
* **Komentarz:**
  * Tabela 4 metod pokazuje porównanie DP nie tylko z termostatem, ale też z heurystyką zachłanną (dogrzewanie poniżej mediany ceny) oraz stałym progiem.
  * W panelu analizy wrażliwości wybieramy z listy parametr $T_{min}$; tabela pokazuje 5 wartości (20,0–22,0 °C) i dla każdej koszt obu metod, oszczędność oraz godziny poniżej $T_{min}$.
  * Liczby zależą od aktywnej doby. Dla doby 2026-10-13 (`results/lab4/sensitivity/comparison.csv`) przy $T_{min}=21{,}5$ °C koszt DP rośnie do 7,28 zł (o 1,93 zł), a oszczędność wynosi 36,1% (4,11 zł), bez wychłodzeń. Dla `doba_szczyt_wieczorny` oszczędność przy 21,5 °C spada do 2,8% (`results/lab8/demo-check.csv`, K6a) — dobry przykład, że wynik zależy od pasma i doby.
  * Klikamy „Eksportuj tabelę do CSV”, pokazując możliwość pobrania pełnej siatki wrażliwości.

### Krok 6: Przypadek błędny — odporność na awarie i walidacja CLI
* **Działanie:** Przełączamy się na chwilę do terminala i uruchamiamy polecenie z błędną, niepełną dobą:
  ```bash
  python -m heating_optimizer --data data/test/doba-invalid.csv --out wyniki/blad.csv
  ```
  oraz próbę z nieliczbową wartością:
  ```bash
  python -m heating_optimizer --t-min nan
  ```
* **Oczekiwany wynik w terminalu:**
  * Niepełna doba: kod wyjścia `1`, komunikat `Błąd: doba-invalid.csv: niepełna doba — brakujące godziny [2, 3, …, 23]`; plik `wyniki/blad.csv` **nie zostaje utworzony** (brak fałszywych planów za 0 zł).
  * NaN: kod wyjścia `2` (błędna opcja wiersza poleceń), komunikat `error: argument --t-min: temperatura musi być skończoną liczbą, otrzymano 'nan'`; obliczenia nie startują.

---

## 4. Wariant awaryjny (Plan B)

Na wypadek nieprzewidzianych problemów technicznych podczas obrony przygotowano:
1. **Brak dostępu do internetu podczas pobierania doby:**
   - Aplikacja posiada wbudowany mechanizm offline fallback.
   - **W środowisku lokalnym / deweloperskim:** w razie braku łączności z API PSE / Open-Meteo endpoint `/api/live` automatycznie ładuje zweryfikowaną próbkę z `data/raw/*-sample.json` (doba 2026-10-13, MD5 `729ecf79…`) i jawnie oznacza w UI źródło jako `source = offline_sample`.
   - **W kontenerze Docker:** w obrazie Docker brak jest katalogu `data/raw/` (udokumentowane ograniczenie i znany błąd **B7** w `docs/tests.md` §7). W razie braku sieci w Dockerze demonstrację wykonujemy na preinstalowanym scenariuszu wzorcowym (`doba_szczyt_wieczorny`) lub za pomocą CLI na pliku `data/processed/doba-live.csv`, ewentualnie przełączamy się na uruchomienie lokalne (`npm run api`).
2. **Problem z kontenerem Docker / portem 8080:**
   - Dostępne jest bezpośrednie uruchomienie deweloperskie: `npm run api` (FastAPI na porcie 8000) oraz `npm run dev` (Vite) na porcie 5173.
   - W ostateczności demonstrację można w 100% przeprowadzić w terminalu za pomocą CLI (`python -m heating_optimizer --data data/processed/doba-live.csv`), które generuje pełną tabelę tekstową i podsumowanie kosztów.
3. **Zapisany wynik tej samej wersji (gdy nie działa ani GUI, ani CLI):**
   - Pokazujemy **zapisany wynik wcześniejszego sprawdzenia**, a nie działającą aplikację, i mówimy to wprost: [`docs/demo-check.md`](./demo-check.md) z tabelą wszystkich kroków demo i plikiem [`results/lab8/demo-check.csv`](../results/lab8/demo-check.csv) (`scripts/check_demo.py`, commit `375b008`, ten sam kod aplikacji co w `v1.0.0`–`v1.0.2`; 2026-11-30).
   - Wynik porównania dla doby bazowej: [`results/lab4/comparison.csv`](../results/lab4/comparison.csv) (5,35 zł vs 11,15 zł, 52,1%).
   - Podajemy przyczynę przejścia do tego wariantu i wersję, której dotyczy zapisany wynik.
4. **Slajdy zapasowe:** w razie pytań szczegółowych do dyspozycji jest 11 slajdów zapasowych w `presentation/slides.pdf` (slajdy 13–23).

---

## 5. Wyniki próby generalnej (notatki obserwatora: Sebastian Król)

* **Termin próby:** 2026-11-24, godz. 11:30.
* **Sprawdzana wersja:** kod `main` @ `95b358d` (stan po Lab 7; kod aplikacji taki sam jak w `v1.0.0`–`v1.0.2`), robocza wersja slajdów przed PR #20.
* **Środowisko testowe:** System Windows 11, przeglądarka Brave, Docker Desktop z obrazem bazowym.
* **Zmierzone czasy poszczególnych modułów:**
  - Slajdy wstępne (1–3: tytuł, problem, dane): **1 min 20 s**
  - Metoda, wyniki bazowe i architektura (slajdy 4–6): **1 min 30 s**
  - Przejście do aplikacji i plan demo (slajdy 7–9): **0 min 40 s**
  - Live Demo GUI (kroki 1–5): **2 min 00 s**
  - Przypadek błędny CLI (krok 6): **0 min 30 s**
  - Wnioski, wymagania i wkład zespołu (slajdy 10–12): **0 min 20 s**
  - **Łączny czas wystąpienia:** **6 minut 20 sekund** (limit 7 minut w pełni zachowany).

### Wnioski z próby i wprowadzone poprawki:
1. **Uproszczenie żargonu:**
   - W pierwotnej wersji pojawiły się sformułowania typu: *„leksykograficzna siatka stanów DP”* oraz *„parametr alfa modelu RC”*.
   - *Korekta:* Zastąpiono je czytelnymi pojęciami: *„algorytm, który najpierw bezwzględnie pilnuje ciepła, a w drugiej kolejności minimalizuje rachunek”* oraz *„tempo ucieczki ciepła przez ściany budynku”*.
2. **Wyjaśnienie opóźnienia bezwładności:**
   - Dodano precyzyjny komentarz, dlaczego termostat dopuszcza godziny chłodu: bezwładność wynosi $d=2$ godziny, więc piec włączony o 15:00 zaczyna efektywnie grzać dopiero o 17:00.
3. **Konkretne liczby zamiast ogólników:**
   - Wycofano z prezentacji ogólne hasło „30–50% oszczędności” na rzecz twardych wyników z plików wynikowych:
     - dla doby ze szczytem wieczornym (`doba_szczyt_wieczorny`): **61,7% (13,92 zł oszczędności)**;
     - dla rzeczywistej doby bazowej (`results/lab4/comparison.csv`): dokładnie **52,1% (5,81 zł oszczędności)**;
     - dla próby wrażliwości ($T_{min}=21{,}5$ °C): **36,1% (4,11 zł)**;
     - dla próby ze stałą ceną energii (`results/lab8/cena-stala/comparison.csv`): **40,0% (4,79 zł)**.

### Pytanie wymagające lepszego dowodu
* **Stwierdzenie bez dowodu zanotowane na próbie:** „30–50% oszczędności” — bez pliku z wynikiem i bez warunków (doba, pasmo, model).
* **Pytanie dodane przy przeglądzie raportu (PR #26):** czy oszczędność to zasługa wyboru tanich godzin, czyli ile zostaje bez zmienności cen.
* **Poprawka:** liczby z plików wyników z warunkami (punkt 3 wyżej) oraz nowe sprawdzenie przy stałej cenie: [`report.md` §5.6](./report.md#56-skąd-bierze-się-oszczędność), [`results/lab8/cena-stala/comparison.csv`](../results/lab8/cena-stala/comparison.csv) — przy stałej cenie zostaje 40 z 52%, więc większość przewagi to mniejsze zużycie energii, nie wybór godzin.

### Wynik ponownego sprawdzenia
* **Treść:** liczby na slajdach i w tym scenariuszu porównane z plikami wyników (`results/lab4/`, `results/lab7/`, `results/lab8/`); scenariusz demo przeliczony skryptem `scripts/check_demo.py` (2026-11-30, commit `375b008`): **12 OK, 2 UWAGA, 0 błędów** ([`demo-check.md`](./demo-check.md)). Kroki 3, 5 i 6 tego scenariusza poprawione do faktycznego zachowania aplikacji (nazwa pliku eksportu, wybór parametru wrażliwości, kod wyjścia `2` dla NaN).
* **Czas:** próba mieściła się w limicie (6 min 20 s / 7 min), a poprawki nie dodały nowych części wystąpienia, tylko zmieniły sformułowania i liczby.

---

## 6. Pytania po prezentacji (i przygotowane odpowiedzi z dowodami)

Zestaw pytań przygotowanych na dyskusję z prowadzącym i audytorium (odsyłacze do slajdów zapasowych na slajdzie 13):

### Pytanie 1: Dlaczego tradycyjny termostat dopuścił godziny poniżej $T_{min}$, skoro pilnuje pasma komfortu?
* **Odpowiedź:** Wynika to z uwzględnienia w modelu fizycznym 2-godzinnego opóźnienia bezwładności cieplnej instalacji ($d=2\text{ h}$). Termostat z histerezą działa czysto reaktywnie: włącza grzałkę dopiero wtedy, gdy temperatura wewnętrzna spadnie do progu $T_{min}$ (21,0 °C). Ze względu na opóźnienie ciepło trafia do pomieszczenia 2 godziny później, w trakcie których temperatura nadal spada (osiągając minimum 20,65 °C). Optymalizator DP działa predykcyjnie — zna model budynku i włącza piec z 2-godzinnym wyprzedzeniem.
* **Dowód:** `docs/experiment.md` sekcje 6 i 7; test TC-03 w `tests/test_logic.py`; slajdy 4 i 15.

### Pytanie 2: Czy oszczędność na poziomie ponad 50% jest gwarantowana w każdym domu i przez cały rok?
* **Odpowiedź:** Nie, i otwarcie wskazujemy to w sekcji ograniczeń projektu (slajd 11). Wynik 52,1% uzyskano dla konkretnej doby jesiennej (13 października 2026 r.) z dużą dynamiką cen RCE (od **0,50 do 1,42 zł/kWh**, średnia 0,80 zł/kWh) oraz dla budynku referencyjnego (grzałka 1,5 kW). W środku mroźnej zimy piec musi pracować niemal nieprzerwanie, więc możliwości przesuwania poboru maleją. Ponadto symulacja zakładała idealną prognozę pogody i cen (dane archiwalne) — błędy prognozy w realnym domu obniżą oszczędność o kilka punktów procentowych.
* **Dowód:** `docs/experiment.md` sekcja 8 (Ograniczenia); `docs/report.md` §3 i §7; `docs/tests.md` sekcja 5 (status wymagania U1); slajdy 3 i 11.

### Pytanie 3: Jak zachowa się algorytm, jeśli ceny energii przez całą dobę będą stałe (taryfa płaska)?
* **Odpowiedź:** Zbadaliśmy ten przypadek w ramach Lab 8 na tej samej dobie, podstawiając średnią stałą cenę 0,7986 zł/kWh (`data/test/doba-live-cena-stala.csv`). Wbrew intuicji, oszczędność nie spada do zera — algorytm DP osiąga **40,0% oszczędności finansowej (4,79 zł na dobie: DP 7,19 zł vs termostat 11,98 zł)**. Wynika to z faktu, że tradycyjny termostat jest słabym punktem odniesienia: przegrzewa budynek aż do 22,87 °C, nie uwzględnia darmowych zysków słonecznych w ciągu dnia i zużywa 15 kWh (10 godzin grzania). Optymalizator DP pilnuje dolnej granicy pasma (temperatura 21,0–21,67 °C), zużywając zaledwie 9 kWh (6 godzin grzania). Oszczędność wynika więc w 100% z redukcji zużycia energii, a nie z arbitrażu cenowego.
* **Dowód:** `docs/report.md` §5.6; pliki wyników `results/lab8/cena-stala/comparison.csv` oraz `observations.csv`; slajdy 17 i 18.

### Pytanie 4: Dlaczego zdecydowaliście się na wersjonowane pliki CSV/JSON zamiast bazy danych SQLite?
* **Odpowiedź:** Zostało to formalnie uzasadnione w decyzji architektonicznej ADR-001. Dane pojedynczej doby to zaledwie 24 wiersze (~1 KB tekstu). Baza danych nie dawała żadnej wartości dodanej, a utrudniała audytowalność eksperymentu. Zapis w plikach CSV pozwala na powiązanie każdej próby badawczej z sumą kontrolną MD5 danych (`729ecf79…`) oraz commitem na GitHubie, co gwarantuje 100% powtarzalność wyników bez konieczności migracji schematów bazodanowych w kontenerze.
* **Dowód:** `docs/decisions/001-storage.md`; `docs/architecture.md` sekcja 4; slajd 6.

### Pytanie 5: Czas obliczeń dla 24 godzin wynosi ok. 0,0033–0,0046 s, ale dla 240 godzin rośnie do 1,24–1,44 s. Jak rozwiązać problem nieliniowego wzrostu złożoności?
* **Odpowiedź:** Złożoność programowania dynamicznego zależy od iloczynu liczby etapów i liczby stanów (dyskretna siatka temperatury $\times$ historia opóźnienia grzałki $d=2$). Dla horyzontu 24 h przestrzeń stanów jest zwarta, co daje czas **0,0033 s** (maszyna wirtualna Linux) i **0,0046 s** (komputer zespołu), czyli spełnia kryterium N1 ($\le 1$ s) z 200–300-krotnym zapasem. Jednak dla 240 h czas rośnie do **1,24–1,44 s**, co opisaliśmy jako znane ograniczenie B3 w `docs/tests.md` §7. W przypadku planowania wielodniowego należałoby wdrożyć ruchomy horyzont predykcji (Receding Horizon) lub przycinanie rzadkich stanów (Beam Search).
* **Dowód:** `docs/tests.md` sekcja 3 (pomiar niefunkcjonalny) oraz sekcja 7 (błąd B3); `results/lab7/timing-summary.csv` i `results/lab7/komputer-seba/timing-summary.csv`; slajdy 9 i 16.

### Pytanie 6: Co się stanie, gdy podczas pobierania danych live serwery PSE nie odpowiedzą?
* **Odpowiedź:** System posiada mechanizmy zabezpieczające przed awarią API publicznych (ADR-001 i UC-01). Po pierwsze, parser sprawdza kompletność 24 godzin — w razie braków przerywa proces i nie dopuszcza do wygenerowania planu dla niepełnej doby. Po drugie, w środowisku deweloperskim endpoint `/api/live` automatycznie przełącza się na zweryfikowaną próbkę archiwalną z `data/raw/*-sample.json` (doba 2026-10-13, MD5 `729ecf79…`) i jawnie zwraca parametr `source = offline_sample`. Z kolei w środowisku produkcyjnym Docker brak katalogu `data/raw/` (znany błąd B7) uniemożliwia fallback do pliku surowego bez internetu — wówczas system chroni integralność danych i zgłasza błąd pobierania, a użytkownik korzysta z zapisanego w repozytorium scenariusza `doba-live.csv`.
* **Dowód:** `docs/architecture.md` sekcja 2.3; `docs/tests.md` sekcja 7 (błąd B7); `tests/test_live_day.py`; slajdy 8 i 13.
