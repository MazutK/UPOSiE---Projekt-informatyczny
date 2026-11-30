# Ściągawka na prezentację demo (1 strona)

Projekt: **Optymalizator ogrzewania elektrycznego przy zmiennych cenach energii**
Aplikacja: [http://localhost:8080](http://localhost:8080) (lub `http://localhost:5173`)

---

### 1. Pięć zdań na obronę projektu (do powiedzenia przy ekranie)

1. **Problem:** Klasyczny termostat z histerezą ignoruje dynamiczne ceny energii i włącza piec w najdroższych godzinach szczytu wieczornego.
2. **Rozwiązanie (metoda):** Zastosowaliśmy programowanie dynamiczne (DP) z horyzontem 24 godzin i leksykograficznym kosztem, które najpierw bezwzględnie pilnuje komfortu cieplnego domowników, a dopiero potem minimalizuje rachunek w złotówkach.
3. **Model budynku:** Uwzględniamy współczynnik stygnięcia ($\alpha$), nasłonecznienie ($\gamma$) oraz 2-godzinne opóźnienie bezwładności cieplnej ($d=2\text{ h}$), co pozwala „naładować” budynek ciepłem w taniej godzinie przed szczytem.
4. **Dane:** Aplikacja działa zarówno na scenariuszach wzorcowych, jak i na rzeczywistych cenach RCE z PSE oraz pogodzie z Open-Meteo pobieranych jednym kliknięciem (z pełnym fallbackiem offline).
5. **Wynik:** Na jednej rzeczywistej dobie (13.10.2026, Warszawa) i jednym budynku referencyjnym plan DP kosztuje **5,35 zł zamiast 11,15 zł** termostatu (−52 %) i ani razu nie schodzi poniżej T_min (termostat: 4 h) — [`results/lab4/comparison.csv`](../results/lab4/comparison.csv). To symulacja na jednej dobie z idealną prognozą cen i pogody, a nie zmierzona oszczędność w prawdziwym domu (granice wniosku: [`experiment.md` §8](./experiment.md#8-wnioski-i-ograniczenia)).

---

### 2. Scenariusz przejścia przez interfejs (krok po kroku na żywo)

1. **Scenariusz bazowy vs szczyt cenowy:**
   - W lewym panelu wybierz `doba_szczyt_wieczorny`.
   - Zwróć uwagę na wykres cen i grzania: termostat grzeje w godzinach 17:00–21:00 (najdroższy prąd), podczas gdy plan DP nagrzał dom wcześniej i w czasie szczytu piec jest całkowicie wyłączony (DP 8,625 zł / 0 h poniżej T_min, termostat 22,545 zł / 5 h; doba syntetyczna — [`demo-check.md`](./demo-check.md), K1).
2. **Dane publiczne live:**
   - W sekcji „Dane publiczne (PSE + Open-Meteo)” kliknij **„Pobierz dobę”**.
   - Aplikacja pobiera realną dobę z PSE i Open-Meteo i automatycznie przelicza plan dla `doba_live`. Gdy któreś źródło nie odpowiada, używa całej próbki offline z 13.10.2026 i komunikat mówi, że wynik nie dotyczy wybranej daty. Uwaga: w Dockerze bez sieci próbki offline nie ma — zostaje poprzednia doba (B7 w [`tests.md`](./tests.md#7-znane-błędy-i-ograniczenia)).
3. **Wymuszenia godzin (Overrides):**
   - W sekcji „Wymuszenia godzin” kliknij np. godzinę **18:00**, ustawiając stan **ON** (wymuś grzanie w drogim szczycie).
   - Zobacz, jak wykres i karty kosztów natychmiast reagują (koszt rośnie, bo użytkownik narzucił swoje ograniczenie). Kliknij **„Wyczyść wymuszenia”**, by wrócić do pełnego optimum.
4. **Pobranie planu (Eksport CSV):**
   - Kliknij przycisk **„Pobierz plan godzinowy (CSV)”** — przeglądarka pobiera gotowy plik CSV ze szczegółowymi decyzjami godzina po godzinie.
5. **Tabela porównania metod (4 warianty):**
   - Przewiń pod tabelę godzinową: widać porównanie DP z klasycznym termostatem, prostą heurystyką zachłanną (dogrzewanie przy cenie poniżej mediany) oraz stałym progiem $T_{min}$.
   - Na `doba_szczyt_wieczorny` DP jest najtańszy (8,625 zł) i jako jedyny ani razu nie schodzi poniżej T_min; reguła zachłanna 10,575 zł / 4 h, stały próg 19,845 zł / 11 h, termostat 22,545 zł / 5 h — [`results/lab8/porownanie-metod.csv`](../results/lab8/porownanie-metod.csv). Dotyczy jednej doby i jednego modelu budynku.
6. **Analiza wrażliwości (Sensitivity Analysis):**
   - Wybierz badanie parametru `T_min` lub `max_overshoot`.
   - Tabela pokazuje, jak zmiana dolnej granicy komfortu wpływa na koszt i oszczędności oraz pozwala wyeksportować siatkę do pliku CSV przyciskiem **„Eksportuj tabelę do CSV”**.

---

### 3. Zespół projektowy

- **Karol Brzozowski** — przygotowanie danych i porównanie metod (Lab 3–4), kontrakt API, NaN → 422 (Z-03, Z-04), testy logiki, raport końcowy
- **Kacper Mazur** — kontrola 24 godzin w danych (Z-01), brak starego planu po błędzie (Z-02), CI, README, wydania `v1.0.0`-`v1.0.2`
- **Sebastian Król** — niezależna kontrola obliczeń, integracja MVP, eksport planu (Z-10), pomiar czasu
- **Sebastian Rączka** — monorepo i GUI, wyniki Lab 4, diagramy (P-02), wymuszenia (Z-05), slajdy i scenariusz
- **Oskar Wysocki** — słownik danych, ADR zapisu danych, doba live (Z-08, Z-09, P-01), test integracyjny, instrukcja użytkownika
- **Patryk Uchman** — kontrola jakości danych, model danych, wersja danych w wynikach (Z-06, Z-07), `tests.md`

Szczegóły i dowody (PR, commity): [`report.md` §8.1](./report.md#81-wkład-zespołu).
