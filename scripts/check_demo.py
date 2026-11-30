"""Lab 8: sprawdzenie scenariusza demo (docs/DEMO.md, 6 kroków) bez przeglądarki.

Uruchomienie z katalogu repozytorium (w aktywnym .venv):
    python scripts/check_demo.py

Woła te same endpointy API, z których korzysta GUI (FastAPI TestClient — pełna warstwa HTTP,
bez uruchamiania serwera), oraz CLI z README. Doba live zapisuje się do katalogu tymczasowego,
nie do data-local/. Wyniki:
    results/lab8/demo-check.csv       — każde sprawdzenie: oczekiwanie, wynik, status
    results/lab8/porownanie-metod.csv — tabela 4 metod (krok 5) dla dwóch dób
    docs/demo-check.md                — raport do repozytorium

Wygląd ekranu (wykresy, kliknięcia, pobranie pliku w przeglądarce) trzeba obejrzeć osobno.
"""

from __future__ import annotations

import csv
import datetime as dt
import os
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "packages" / "core" / "src"), str(ROOT / "apps" / "api" / "src")]
os.environ["HEMS_LIVE_DIR"] = tempfile.mkdtemp(prefix="hems-live-")  # Z-09: nie do repo
os.environ.pop("HEMS_DATA_DIR", None)

OUT = ROOT / "results" / "lab8"
PEAK = range(17, 21)  # godziny 17:00–21:00
checks: list[dict[str, str]] = []


def check(cid: str, step: str, what: str, expected: str, ok: bool | None, got: str) -> None:
    status = "OK" if ok else ("UWAGA" if ok is None else "BŁĄD")
    checks.append(
        {
            "id": cid,
            "krok": step,
            "sprawdzenie": what,
            "oczekiwane": expected,
            "wynik": got,
            "status": status,
        }
    )
    print(f"[{status:5}] {cid} {what}: {got}")


# --- klient: prawdziwe HTTP przez TestClient; bez fastapi — bezpośrednio warstwa service -------
try:
    from fastapi.testclient import TestClient
    from hems_api.main import app

    _client = TestClient(app)
    MODE = "HTTP (FastAPI TestClient, te same endpointy co GUI)"

    def call(method: str, url: str, body: dict | None = None, raw: str | None = None):
        if raw is not None:
            r = _client.request(
                method, url, content=raw, headers={"Content-Type": "application/json"}
            )
        else:
            r = _client.request(method, url, json=body)
        return r.status_code, r.json()

except ImportError:  # tylko do przygotowania skryptu bez pakietów API
    import importlib
    import types

    from pydantic import ValidationError

    pkg = types.ModuleType("hems_api")  # pakiet bez __init__ (ten importuje fastapi)
    pkg.__path__ = [str(ROOT / "apps" / "api" / "src" / "hems_api")]
    sys.modules["hems_api"] = pkg
    schemas = importlib.import_module("hems_api.schemas")
    service = importlib.import_module("hems_api.service")

    MODE = "bez HTTP (wywołania warstwy service) — fastapi niedostępne"
    ROUTES = {
        "/api/optimize": (schemas.OptimizeRequest, service.optimize),
        "/api/compare": (schemas.CompareRequest, service.compare),
        "/api/sensitivity": (schemas.SensitivityRequest, service.sensitivity),
    }

    def call(method: str, url: str, body: dict | None = None, raw: str | None = None):
        try:
            if url.startswith("/api/live"):
                date = url.split("date=")[1] if "date=" in url else None
                return 200, service.get_live_day(date).model_dump()
            model, fn = ROUTES[url]
            req = model.model_validate_json(raw) if raw is not None else model(**(body or {}))
            return 200, fn(req).model_dump()
        except ValidationError as e:
            return 422, {"detail": str(e)}
        except FileNotFoundError as e:
            return 404, {"detail": str(e)}
        except ValueError as e:
            return 422, {"detail": str(e)}


def on_hours(rows: list[dict], key: str) -> list[int]:
    return [r["hour"] for r in rows if r[key] == 1]


def diagnose_sources(date: str) -> tuple[bool | None, str]:
    """Woła PSE i Open-Meteo osobno z długim limitem czasu i mierzy czas odpowiedzi."""
    import time

    from heating_optimizer.data_sources import fetch_open_meteo_day, fetch_pse_day

    parts, slow, failed = [], False, False
    for name, fetch in (
        ("PSE", lambda: fetch_pse_day(date, timeout=20.0)),
        ("Open-Meteo", lambda: fetch_open_meteo_day(date, timeout=20.0)),
    ):
        start = time.perf_counter()
        try:
            got = fetch()
            took = time.perf_counter() - start
            hours = len(got) if isinstance(got, dict) else len(got[0])
            parts.append(f"{name}: OK, {hours} h, {took:.1f} s")
            slow = slow or took >= 3.0
        except Exception as e:  # diagnoza: chcemy zobaczyć każdą przyczynę
            took = time.perf_counter() - start
            parts.append(f"{name}: {type(e).__name__} po {took:.1f} s ({str(e)[:90]})")
            failed = True
    if failed:
        return False, "; ".join(parts) + " — brak połączenia ze źródłem na tym komputerze"
    if slow:
        return None, "; ".join(
            parts
        ) + " — źródła działają, ale odpowiadają wolniej niż 3 s, na które czeka aplikacja"
    return None, "; ".join(parts) + " — źródła działają szybko; przyczyna offline inna niż czas"


def cli(*args: str) -> subprocess.CompletedProcess[str]:
    env = dict(
        os.environ, PYTHONIOENCODING="utf-8", PYTHONPATH=str(ROOT / "packages" / "core" / "src")
    )
    return subprocess.run(
        [sys.executable, "-m", "heating_optimizer", *args],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
    )


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    live_date = (
        sys.argv[1] if len(sys.argv) > 1 else (dt.date.today() - dt.timedelta(days=1)).isoformat()
    )

    # --- przypadek poprawny i błędny z presentation.md (CLI) -----------------------------------
    with tempfile.TemporaryDirectory() as tmp:
        good = cli("--data", "data/processed/doba-live.csv", "--out", str(Path(tmp) / "plan.csv"))
        check(
            "K0a",
            "0. przygotowanie",
            "CLI, doba-live.csv",
            "kod 0; 5.35 / 11.15 zł; 52.1%",
            good.returncode == 0
            and "5.35" in good.stdout
            and "11.15" in good.stdout
            and "(52.1%)" in good.stdout,
            f"kod {good.returncode}; "
            + next(
                (line.strip() for line in good.stdout.splitlines() if "Oszczędność" in line),
                "brak podsumowania",
            ),
        )
        bad = cli("--data", "data/test/doba-invalid.csv", "--out", str(Path(tmp) / "bad.csv"))
        check(
            "K0b",
            "0. przygotowanie",
            "CLI, doba-invalid.csv (przypadek błędny)",
            "kod 1; „niepełna doba”; brak pliku",
            bad.returncode == 1
            and "niepełna doba" in bad.stderr
            and not (Path(tmp) / "bad.csv").exists(),
            f"kod {bad.returncode}; {bad.stderr.strip()[:90]}",
        )

    # --- krok 1: szczyt wieczorny -------------------------------------------------------------
    s, base = call("POST", "/api/optimize", {"scenario": "doba_szczyt_wieczorny"})
    rows = base.get("rows", [])
    term_on, dp_on = on_hours(rows, "thermostat_state"), on_hours(rows, "optimal_state")
    check(
        "K1a",
        "1. szczyt wieczorny",
        "termostat grzeje w 17:00–21:00",
        "stan 1 w godz. 17–20",
        s == 200 and all(h in term_on for h in PEAK),
        f"HTTP {s}; termostat grzeje w {term_on}",
    )
    check(
        "K1b",
        "1. szczyt wieczorny",
        "DP nie grzeje w 17:00–21:00",
        "stan 0 w godz. 17–20",
        s == 200 and not any(h in dp_on for h in PEAK),
        f"DP grzeje w {dp_on}",
    )
    if s == 200:
        o, t = base["optimal"], base["thermostat"]
        check(
            "K1c",
            "1. szczyt wieczorny",
            "koszt i komfort",
            "DP tańszy, 0 h poniżej T_min",
            o["cost_pln"] < t["cost_pln"] and o["hours_below_t_min"] == 0,
            f"DP {o['cost_pln']:.3f} zł / {o['hours_below_t_min']} h; termostat {t['cost_pln']:.3f} zł / "
            f"{t['hours_below_t_min']} h; oszczędność {base['saving_pct']:.1f}%",
        )

    # --- krok 2: dane live ----------------------------------------------------------------------
    s, live = call("GET", f"/api/live?date={live_date}")
    src = live.get("source", "?")
    check(
        "K2a",
        "2. dane live",
        f"Pobierz dobę ({live_date})",
        "źródło live_api, komunikat z datą",
        (s == 200 and src == "live_api") or (None if s == 200 else False),
        f"HTTP {s}; źródło {src}; {live.get('message', live.get('detail', ''))[:110]}",
    )
    if src != "live_api":
        check(
            "K2c",
            "2. dane live",
            "diagnoza: każde źródło osobno, czekanie do 20 s",
            "oba źródła odpowiadają w < 3 s (tyle czeka aplikacja)",
            *diagnose_sources(live_date),
        )
    s2, lres = call("POST", "/api/optimize", {"scenario": live.get("scenario_name", "doba_live")})
    check(
        "K2b",
        "2. dane live",
        "plan dla doby live",
        "24 godziny, koszt w zł",
        s2 == 200 and lres.get("hours") == 24,
        f"HTTP {s2}; godzin {lres.get('hours')}; DP {lres.get('optimal', {}).get('cost_pln', '?')} zł",
    )

    # --- krok 3: wymuszenie 18:00 ---------------------------------------------------------------
    s, forced = call(
        "POST", "/api/optimize", {"scenario": "doba_szczyt_wieczorny", "overrides": {"18": 1}}
    )
    if s == 200 and rows:
        r18 = forced["rows"][18]
        check(
            "K3",
            "3. wymuszenia",
            "wymuszone grzanie o 18:00",
            "DP: stan 1 o 18:00, koszt rośnie, termostat bez zmian",
            r18["optimal_state"] == 1
            and forced["optimal"]["cost_pln"] > base["optimal"]["cost_pln"]
            and forced["thermostat"]["cost_pln"] == base["thermostat"]["cost_pln"],
            f"stan o 18:00 = {r18['optimal_state']}; DP {base['optimal']['cost_pln']:.3f} → "
            f"{forced['optimal']['cost_pln']:.3f} zł; termostat {forced['thermostat']['cost_pln']:.3f} zł",
        )
    else:
        check("K3", "3. wymuszenia", "wymuszone grzanie o 18:00", "HTTP 200", False, f"HTTP {s}")

    # --- krok 4: eksport CSV ----------------------------------------------------------------------
    button = (ROOT / "apps/web/src/features/export/ExportPlanButton.tsx").read_text(
        encoding="utf-8"
    )
    fields = {"optimal_cost_pln", "thermostat_cost_pln", "optimal_state", "thermostat_state"}
    has_fields = bool(rows) and len(rows) == 24 and fields <= set(rows[0])
    check(
        "K4",
        "4. eksport CSV",
        "dane do pliku planu",
        "24 wiersze z kosztami obu metod; nazwa pliku plan_grzania_…",
        None if has_fields and "plan_grzania_" in button else False,
        "API zwraca komplet pól, przycisk składa plik plan_grzania_…; samo pobranie w przeglądarce — do obejrzenia na próbie"
        if has_fields
        else "brak pól w odpowiedzi API",
    )

    # --- krok 5: porównanie 4 metod ---------------------------------------------------------------
    table = []
    for scen in ("doba_szczyt_wieczorny", "doba_live"):
        s, cmp_ = call("POST", "/api/compare", {"scenario": scen})
        methods = cmp_.get("methods", [])
        for m in methods:
            table.append(
                {
                    "scenariusz": scen,
                    **{
                        k: m[k]
                        for k in (
                            "method",
                            "cost_pln",
                            "energy_kwh",
                            "heating_hours",
                            "hours_below_t_min",
                            "min_temp_c",
                            "saving_pct",
                        )
                    },
                }
            )
        dp = next((m for m in methods if m["method"] == "dp"), None)
        cheapest = min(methods, key=lambda m: m["cost_pln"]) if methods else None
        check(
            f"K5{'a' if scen.endswith('wieczorny') else 'b'}",
            "5. porównanie metod",
            scen,
            "4 metody; DP najtańszy i 0 h poniżej T_min",
            s == 200 and len(methods) == 4 and dp is cheapest and dp["hours_below_t_min"] == 0,
            "; ".join(
                f"{m['method']} {m['cost_pln']:.3f} zł/{m['hours_below_t_min']} h" for m in methods
            )
            or f"HTTP {s}",
        )
    with (OUT / "porownanie-metod.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0]) if table else ["brak"])
        w.writeheader()
        w.writerows(table)

    # --- krok 6: analiza wrażliwości ----------------------------------------------------------------
    for param, cid in (("t_min", "K6a"), ("max_overshoot", "K6b")):
        s, sens = call(
            "POST", "/api/sensitivity", {"scenario": "doba_szczyt_wieczorny", "parameter": param}
        )
        vals = [r["value"] for r in sens.get("rows", [])]
        check(
            cid,
            "6. wrażliwość",
            f"parametr {param}",
            "5 wartości rosnąco, oszczędność dla każdej",
            s == 200 and len(vals) == 5 and vals == sorted(vals),
            f"HTTP {s}; "
            + "; ".join(f"{r['value']:g}: {r['saving_pct']:.1f}%" for r in sens.get("rows", [])),
        )

    # --- błąd w GUI: nieznany scenariusz ------------------------------------------------------------
    s, err = call("POST", "/api/optimize", {"scenario": "nie_ma_takiej_doby"})
    check(
        "K7",
        "błąd",
        "nieznany scenariusz",
        "HTTP 404 z komunikatem",
        s == 404,
        f"HTTP {s}; {str(err.get('detail'))[:80]}",
    )

    write_reports(live_date)
    failed = [c for c in checks if c["status"] == "BŁĄD"]
    print(
        f"\nOK: {sum(c['status'] == 'OK' for c in checks)}, UWAGA: "
        f"{sum(c['status'] == 'UWAGA' for c in checks)}, BŁĄD: {len(failed)}"
    )
    return 1 if failed else 0


def write_reports(live_date: str) -> None:
    with (OUT / "demo-check.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(checks[0]))
        w.writeheader()
        w.writerows(checks)
    try:
        sha = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True
        ).stdout.strip()
    except OSError:
        sha = "?"
    md = [
        "# Sprawdzenie scenariusza demo (Lab 8)",
        "",
        "Sprawdzono scenariusz z [`DEMO.md`](./DEMO.md) (6 kroków) oraz przypadek poprawny i błędny z "
        "[`presentation.md`](./presentation.md).",
        "",
        "| Element | Wartość |",
        "|---|---|",
        f"| Data | {dt.datetime.now():%Y-%m-%d %H:%M} |",
        f"| Kod | commit `{sha}` (kod aplikacji jak na `main`; gałąź `feature/lab8-oskar` zmienia tylko dokumentację i dodaje ten skrypt) |",
        f"| Środowisko | {platform.system()} {platform.release()}, Python {platform.python_version()} |",
        f"| Sposób | `python scripts/check_demo.py` — {MODE} oraz CLI z README |",
        f"| Doba live | data {live_date}; zapis do katalogu tymczasowego, nie do `data-local/` |",
        "| Wyniki | [`results/lab8/demo-check.csv`](../results/lab8/demo-check.csv), "
        "[`results/lab8/porownanie-metod.csv`](../results/lab8/porownanie-metod.csv) |",
        "",
        "## Wynik",
        "",
        "| ID | Krok | Sprawdzenie | Oczekiwane | Wynik | Status |",
        "|---|---|---|---|---|---|",
    ]
    md += [
        f"| {c['id']} | {c['krok']} | {c['sprawdzenie']} | {c['oczekiwane']} | {c['wynik'].replace('|', '/')} | "
        f"**{c['status']}** |"
        for c in checks
    ]
    problems = [c for c in checks if c["status"] != "OK"]
    md += ["", "## Co działa, co nie", ""]
    md += [f"- **{c['id']} ({c['status']})** — {c['wynik']}" for c in problems] or [
        "- Wszystkie sprawdzenia OK."
    ]
    md += [
        "",
        "## Czego to sprawdzenie nie obejmuje",
        "",
        "- wyglądu ekranu: wykresów, kolorów, układu kolumn i samych kliknięć — trzeba je obejrzeć w przeglądarce "
        "podczas próby prezentacji;",
        "- pobrania pliku CSV przez przeglądarkę (krok 4) — sprawdzono dane z API i kod przycisku, nie sam plik;",
        "- Dockera (`docker compose up --build`) — sprawdza Kacper przy odbiorze `v1.0.0`; w obrazie nie ma "
        "`data/raw/`, więc bez sieci krok 2 nie ma próbki offline (B7 w [`tests.md`](./tests.md)).",
        "",
        "Wynik dotyczy jednej doby i jednego modelu budynku — to sprawdzenie działania demo, nie ocena oszczędności.",
        "",
    ]
    (ROOT / "docs" / "demo-check.md").write_text("\n".join(md), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    sys.exit(main())
