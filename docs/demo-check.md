# Sprawdzenie scenariusza demo (Lab 8)

Sprawdzono scenariusz z [`DEMO.md`](./DEMO.md) (6 kroków) oraz przypadek poprawny i błędny z [`presentation.md`](./presentation.md).

| Element | Wartość |
|---|---|
| Data | 2026-11-30 15:27 |
| Kod | commit `375b008` (kod aplikacji jak na `main`; gałąź `feature/lab8-oskar` zmienia tylko dokumentację i dodaje ten skrypt) |
| Środowisko | Windows 11, Python 3.13.3 |
| Sposób | `python scripts/check_demo.py` — HTTP (FastAPI TestClient, te same endpointy co GUI) oraz CLI z README |
| Doba live | data 2026-11-23; zapis do katalogu tymczasowego, nie do `data-local/` |
| Wyniki | [`results/lab8/demo-check.csv`](../results/lab8/demo-check.csv), [`results/lab8/porownanie-metod.csv`](../results/lab8/porownanie-metod.csv) |

## Wynik

| ID | Krok | Sprawdzenie | Oczekiwane | Wynik | Status |
|---|---|---|---|---|---|
| K0a | 0. przygotowanie | CLI, doba-live.csv | kod 0; 5.35 / 11.15 zł; 52.1% | kod 0; Oszczędność: 5.81 zł (52.1%) | **OK** |
| K0b | 0. przygotowanie | CLI, doba-invalid.csv (przypadek błędny) | kod 1; „niepełna doba”; brak pliku | kod 1; Błąd: doba-invalid.csv: niepełna doba — brakujące godziny [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, | **OK** |
| K1a | 1. szczyt wieczorny | termostat grzeje w 17:00–21:00 | stan 1 w godz. 17–20 | HTTP 200; termostat grzeje w [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20] | **OK** |
| K1b | 1. szczyt wieczorny | DP nie grzeje w 17:00–21:00 | stan 0 w godz. 17–20 | DP grzeje w [0, 1, 2, 3, 4, 5, 6, 10, 11, 12, 13] | **OK** |
| K1c | 1. szczyt wieczorny | koszt i komfort | DP tańszy, 0 h poniżej T_min | DP 8.625 zł / 0 h; termostat 22.545 zł / 5 h; oszczędność 61.7% | **OK** |
| K2a | 2. dane live | Pobierz dobę (2026-11-23) | źródło live_api, komunikat z datą | HTTP 200; źródło offline_sample; Nie udało się pobrać pełnej doby 2026-11-23 (URLError). Użyto próbki offline z 2026-10-13 — wynik NIE dotyczy  | **UWAGA** |
| K2c | 2. dane live | diagnoza: każde źródło osobno, czekanie do 20 s | oba źródła odpowiadają w < 3 s (tyle czeka aplikacja) | PSE: URLError po 0.1 s (<urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: self-signed cer); Open-Meteo: OK, 24 h, 0.1 s — brak połączenia ze źródłem na tym komputerze | **BŁĄD** |
| K2b | 2. dane live | plan dla doby live | 24 godziny, koszt w zł | HTTP 200; godzin 24; DP 5.3469 zł | **OK** |
| K3 | 3. wymuszenia | wymuszone grzanie o 18:00 | DP: stan 1 o 18:00, koszt rośnie, termostat bez zmian | stan o 18:00 = 1; DP 8.625 → 10.950 zł; termostat 22.545 zł | **OK** |
| K4 | 4. eksport CSV | dane do pliku planu | 24 wiersze z kosztami obu metod; nazwa pliku plan_grzania_… | API zwraca komplet pól, przycisk składa plik plan_grzania_…; samo pobranie w przeglądarce — do obejrzenia na próbie | **UWAGA** |
| K5a | 5. porównanie metod | doba_szczyt_wieczorny | 4 metody; DP najtańszy i 0 h poniżej T_min | dp 8.625 zł/0 h; termostat 22.545 zł/5 h; zachlanna 10.575 zł/4 h; progowo 19.845 zł/11 h | **OK** |
| K5b | 5. porównanie metod | doba_live | 4 metody; DP najtańszy i 0 h poniżej T_min | dp 5.347 zł/0 h; termostat 11.152 zł/4 h; zachlanna 7.041 zł/0 h; progowo 6.966 zł/7 h | **OK** |
| K6a | 6. wrażliwość | parametr t_min | 5 wartości rosnąco, oszczędność dla każdej | HTTP 200; 20: 74.5%; 20.5: 71.3%; 21: 61.7%; 21.5: 2.8%; 22: 12.6% | **OK** |
| K6b | 6. wrażliwość | parametr max_overshoot | 5 wartości rosnąco, oszczędność dla każdej | HTTP 200; 0: 61.7%; 0.5: 61.7%; 1: 61.7%; 1.5: 61.7%; 2: 61.7% | **OK** |
| K7 | błąd | nieznany scenariusz | HTTP 404 z komunikatem | HTTP 404; nieznany scenariusz 'nie_ma_takiej_doby'; dostępne: doba_live, doba_mroz, doba_s | **OK** |

## Co działa, co nie

- **K2a (UWAGA)** — HTTP 200; źródło offline_sample; Nie udało się pobrać pełnej doby 2026-11-23 (URLError). Użyto próbki offline z 2026-10-13 — wynik NIE dotyczy 
- **K2c (BŁĄD)** — PSE: URLError po 0.1 s (<urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: self-signed cer); Open-Meteo: OK, 24 h, 0.1 s — brak połączenia ze źródłem na tym komputerze
- **K4 (UWAGA)** — API zwraca komplet pól, przycisk składa plik plan_grzania_…; samo pobranie w przeglądarce — do obejrzenia na próbie

## Czego to sprawdzenie nie obejmuje

- wyglądu ekranu: wykresów, kolorów, układu kolumn i samych kliknięć — trzeba je obejrzeć w przeglądarce podczas próby prezentacji;
- pobrania pliku CSV przez przeglądarkę (krok 4) — sprawdzono dane z API i kod przycisku, nie sam plik;
- Dockera (`docker compose up --build`) — sprawdza Kacper przy odbiorze `v1.0.0`; w obrazie nie ma `data/raw/`, więc bez sieci krok 2 nie ma próbki offline (B7 w [`tests.md`](./tests.md)).

Wynik dotyczy jednej doby i jednego modelu budynku — to sprawdzenie działania demo, nie ocena oszczędności.
