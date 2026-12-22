# TODO po przeglądzie kodu (2026-12-22)

Źródło: przeglądy agentów `api-reviewer` (`POST /links` i reszta API) i `reviewer` (frontend).
Uwagi wynikają z czytania kodu i nie zostały odtworzone uruchomieniem. W kodzie sprawdzono
dodatkowo tylko wyścig w odświeżaniu statystyk. Numery linii dotyczą commita `1c47c7e`.

## Wymaga decyzji

Zależy od tego, czy API będzie publiczne. Nie sprawdzono, czy przed aplikacją stoi proxy
z kontrolą dostępu lub limitem.

- [ ] Kontrola dostępu do `DELETE /links/{code}` i `GET /links/{code}/stats` (`main.py:114-127`).
- [ ] Limit żądań dla `POST /links` (`main.py:81-86`).
- [ ] Dłuższy domyślny kod: 4 znaki to ok. 1,68 mln kombinacji (`config.py:14`).
- [ ] Czy odrzucać adresy z loginem i hasłem oraz adresy samego skracacza (`main.py:53,87`).
- [ ] Czy dopuszczać ponowne użycie skasowanego kodu (`main.py:124`). Blokada może wymagać zmiany
  schematu, a migracji nie ma.

## Ważne

- [ ] Wyścig przy „Odśwież statystyki”: dodanie linku w trakcie przesuwa wyniki. Scalać po `code`,
  nie po indeksie, i nie włączać przycisku w trakcie odświeżania (`frontend/src/main.ts:97,137-145`).
- [ ] `/ready` ma zwracać 503, a nie 500, gdy nie da się otworzyć bazy (`db.py:35`, `main.py:73-77`).
- [ ] Ograniczyć `redirect_status` do 301, 302, 303, 307, 308 (`config.py:15`). Przy 301/308
  przeglądarka może zapamiętać przekierowanie do skasowanego linku.
- [ ] Test, że przekierowanie używa `redirect_status` z ustawień (`tests/test_main.py`).

## Drobne: API

- [ ] `OperationalError` (zablokowana baza, pełny dysk) daje 500 (`main.py:93`).
- [ ] Możliwe `database is locked` pod obciążeniem: brak WAL (`db.py:20`, `main.py:105-108`).
- [ ] `/ready` sprawdza tylko odczyt (`main.py:75`).
- [ ] Logować przyczynę nieudanego `/ready` (`main.py:42,76-77`).
- [ ] Brak limitu rozmiaru ciała żądania (`main.py:52-53,83`).
- [ ] Względne ścieżki `links.db` i `.env`: start z innego katalogu tworzy pustą bazę
  (`config.py:11,13`).
- [ ] `/r/{code}` obsługuje tylko GET, więc HEAD dostaje 405 (`main.py:99`).

## Drobne: testy API

- [ ] Sprawdzać `short_url` i `url` w odpowiedzi 201 (`tests/test_main.py:10-18`).
- [ ] Błędne wejście: `ftp://`, `javascript:`, brak pola `url`, zbyt długi adres.
- [ ] Wyczerpanie prób: liczba prób i treść `detail` (`tests/test_main.py:93-96`).
- [ ] Licznik przy dwóch linkach i przy równoległych żądaniach (`tests/test_main.py:30-35`).
- [ ] Granice `redirect_status` i skrajne `code_length` (3, 32).
- [ ] Odizolować testy od `.env` i zmiennych `SHORT_URL_*` (`tests/conftest.py`,
  `tests/test_config.py`).

## Drobne: frontend

- [ ] Błąd przy odświeżaniu statystyk nie jest pokazywany, a linki z 404 zostają w historii
  (`src/main.ts:140-145`).
- [ ] Odmiana: „0 kliki”, „5 kliki” (`src/main.ts:90`).
- [ ] „Kopiuj” może utknąć na „Skopiowano” (`src/main.ts:52-61`).
- [ ] Dwie karty nadpisują sobie historię (`src/main.ts:24,100-103`).
- [ ] Starsza odpowiedź statystyk może nadpisać nowszą (`src/main.ts:148-165`).
- [ ] Wklejony cały krótki link w polu kodu daje mylący błąd (`src/main.ts:153`).
- [ ] Przy wyłączonym API w dev widać „Błąd serwera (HTTP 502)” (`src/api.ts:39-45`).
- [ ] Komunikat dla 422 nie wspomina o limicie długości adresu (`src/api.ts:25`).
- [ ] Długi URL w wyniku statystyk może wyjść poza kartę (`src/style.css`).
- [ ] Testy logiki z `src/main.ts` (scalanie statystyk, odmiana, kopiowanie).
- [ ] Brak `favicon.ico` (404 w konsoli, z testu w przeglądarce).

## Hooki i infrastruktura

Z przeglądu agenta `reviewer`. Niczego nie uruchamiano. W kodzie potwierdzono tylko, że w
`monitoring/` nic nie używa `duration_ms`. Nie sprawdzono, czy reguły `Read(...)` same
zatrzymują opisane obejścia.

### Ważne

- [ ] Allowlista `Bash(git diff *)` pozwala bez pytania wypisać `.env` (`--no-index`) i zapisać
  plik (`--output`). `guard-api.sh` nie obejmuje `git` (`.claude/settings.json:14`). To samo
  uprawnienie jest w `allowed-tools` skilli `api-review` i `commit-msg` (`.claude/skills/`).
- [ ] Ochronę `.env` da się obejść: `.env.local`, `.env.production`, `. ./.env`, `cp`, `rg`, `xxd`,
  `grep -rn` po całym repo (`.claude/hooks/guard-api.sh:16`, `.github/hooks/guard-api.sh:34`).
- [ ] Copilot: odczyt `.env` narzędziem plikowym i edycja `uv.lock` nie są blokowane, a `uv pip sync`
  i `uv pip uninstall` przechodzą (`.github/hooks/guard-api.sh:29-30`). Drugi brak dotyczy też
  `.claude/hooks/guard-api.sh:11`.
- [ ] Copilot nie ma odpowiednika `block-force-push.sh` ani `pytest-on-test.sh`
  (`.github/hooks/api.json`).
- [ ] Brak testów obu `guard-api.sh`.

### Drobne

- [ ] Blokada force-push przepuszcza `--mirror`, `sudo -u … git push -f`,
  `git --git-dir … push -f` i `--force` po przekierowaniu
  (`.claude/hooks/block_force_push.py:17,38-46,64-65`).
- [ ] Blokada force-push daje fałszywe alarmy dla heredoca i komentarza
  (`.claude/hooks/block_force_push.py:21-31`).
- [ ] `.github/hooks/py-check.sh:18` może przeformatować plik tylko wymieniony w treści i gubi
  ścieżki ze spacjami.
- [ ] Sprawdzić w dokumentacji komentarz o exit 2 w PostToolUse (`.claude/hooks/py-check.sh:4`).
- [ ] `monitoring/smoke.sh:24`: jeden błąd `curl` przerywa skrypt mimo pętli z 60 próbami.
- [ ] Pole wyszukiwania w dashboardzie trafia do regexu bez ucieczki
  (`monitoring/grafana/dashboards/short-url-logs.json:189`).
- [ ] CI: przypiąć `actions/checkout` przez SHA (`.github/workflows/ci.yaml:17`).
- [ ] CI nie buduje obrazu Dockera (`.github/workflows/ci.yaml:27-32`).
- [ ] Zdanie, że dashboard korzysta z `duration_ms=`, jest błędne: `CLAUDE.md`,
  `.github/copilot-instructions.md` i oba pliki `api-planner`. Poprawić opis albo dodać panel.

## Spójność i dokumentacja

Z dalszego przeglądu agenta `reviewer`. Niczego nie uruchamiano ani dodatkowo nie weryfikowano.

### Ważne

- [ ] `/api-review` wysyła cały diff, także frontend, hooki i Docker, tylko do `api-reviewer`.
  Zmiany spoza API kierować do `reviewer` (`.claude/skills/api-review/SKILL.md:14,19`,
  `.github/skills/api-review/SKILL.md:13`).
- [ ] `/api-review` pomija nieśledzone pliki, gdy diff nie jest pusty, i po cichu ucina go po
  600 liniach (`.claude/skills/api-review/SKILL.md:14,20`,
  `.github/skills/api-review/SKILL.md:10,15`).
- [ ] Compose zawsze ustawia domyślne `4` i `307`, więc zmiana domyślnych w `config.py` nie
  zadziała w Dockerze (`docker-compose.yml:11-12`).

### Drobne

- [ ] `.gitignore:6` ignoruje tylko `.env`, więc np. `frontend/.env.local` da się zacommitować.
- [ ] README: compose nie uruchamia frontendu, brakuje `API_PORT`, `GRAFANA_PORT`,
  `GRAFANA_ADMIN_PASSWORD` (domyślnie `admin`), informacji, które `SHORT_URL_*` przechodzą przez
  compose, i jak sprawdzić wynik `smoke` (`README.md:34-40`).
- [ ] `CLAUDE.md`: nowy moduł trzeba dopisać w `Dockerfile:16` i `.dockerignore`.
- [ ] Lista testów pomija `tests/test_force_push_hook.py` (`CLAUDE.md`,
  `.github/copilot-instructions.md`).
- [ ] Opis allowlisty w `CLAUDE.md` pomija `git diff`, `git status` i `git log`.
- [ ] `docs/analiza-projektu.md` miesza stan sprzed i po dodaniu DELETE. Zaktualizować albo
  oznaczyć jako migawkę z datą i commitem.
- [ ] Zasada synchronizacji wymienia tylko `api-reviewer`, pomija `api-planner` i `reviewer`
  (`CLAUDE.md`, `.github/copilot-instructions.md`).
- [ ] `.github/copilot-instructions.md` nie opisuje agentów `api-planner` i `reviewer`.
