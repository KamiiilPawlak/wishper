<p align="center">
  <img src="./docs/assets/wishpher-logo.png" alt="Wishpher Logo" width="220" />
</p>

<h1 align="center">Wishper</h1>

<p align="center">
  <strong>Automatyczne przetwarzanie, transkrypcja i analiza nagrań audio przy użyciu lokalnych modeli AI.</strong>
</p>

<p align="center">
  <a href="#-o-projekcie">O projekcie</a> •
  <a href="#-kluczowe-funkcje">Funkcje</a> •
  <a href="#-szybki-start">Szybki start</a> •
  <a href="#%EF%B8%8F-stack-technologiczny">Stack</a> •
  <a href="#-roadmapa">Roadmapa</a>
</p>

---

## 💡 O projekcie

aplikacja służąca do automatycznej zamiany nagrań audio (MP3) na tekst, ich głębokiej analizy oraz tworzenia gotowych materiałów do publikacji.

System działa w oparciu o lokalne modele AI (`faster-whisper`) oraz lekkie heurystyki NLP (`sumy`, `KeyBERT`, `sentence-transformers`), co gwarantuje pełną prywatność danych, brak opłat za API, pracę bez karty graficznej oraz nieograniczone możliwości przetwarzania.

---

## Funkcje

- 🎙️ **Upload MP3:** Przesyłanie nagrań i bezpieczne przechowywanie na lokalnym storage (filesystem).
- 📝 **Transkrypcja (STT):** Zamiana mowy na tekst z dokładnymi znacznikami czasu (`faster-whisper`).
- 🧮 **Analiza heurystyczna (NLP):** Automatyczne generowanie streszczenia (`sumy`), podziału na rozdziały (`sentence-transformers`) oraz propozycji tytułu i opisu na bazie słów kluczowych (`KeyBERT`) — bez LLM, w pełni na CPU.
- 🎬 **Automatyczne napisy:** Generowanie gotowych plików `.srt` bez angażowania modeli AI.
- ⚡ **Asynchroniczne przetwarzanie:** Długie zadania wykonywane w tle (Celery + Redis) bez blokowania interfejsu.
- 🖥️ **Interfejs webowy:** Przesyłanie nagrań bezpośrednio z przeglądarki (drag&drop lub wybór pliku), walidacja formatu i rozmiaru po stronie klienta.

---

## 🚀 Szybki start

### Wymagania

- Docker + Docker Compose
- (opcjonalnie, do pracy bez Dockera) Python 3.12 + [uv](https://docs.astral.sh/uv/), Node 22 + npm

### Uruchomienie (Docker, rekomendowane)

```bash
./run.sh env-setup   # Windows: .\run.ps1 env-setup
./run.sh docker-up   # Windows: .\run.ps1 docker-up
```

`env-setup` trzeba odpalić tylko raz (kopiuje `.env.example` → `.env`). `docker-up` buduje obrazy, podnosi cały stack (Postgres, Redis, backend, worker, frontend) i czeka, aż wszystko będzie `healthy` — migracje Alembica uruchamiają się automatycznie przy starcie backendu.

Po starcie:

- Backend / Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- Frontend: [http://localhost:5173](http://localhost:5173)

### Dostępne komendy (`run.sh` / `run.ps1`)

| Komenda | Co robi |
| :-- | :-- |
| `env-setup` | Kopiuje `.env.example` → `.env` (root i `backend/`), jeśli jeszcze nie istnieją |
| `docker-up` | Buduje i uruchamia cały stack w Dockerze, czeka na `healthy` |
| `docker-down` | Zatrzymuje stack (bez usuwania wolumenów) |
| `docker-logs [serwis]` | Podgląd logów na żywo (wszystkie serwisy albo jeden, np. `backend`) |
| `docker-migrate` | Ręcznie uruchamia migracje Alembica w działającym kontenerze backendu |
| `docker-reset` | **Usuwa wolumeny** (baza, cache whisper/nltk, node_modules) i odbudowuje stack od zera |
| `dev-backend` | Uruchamia backend lokalnie (bez Dockera), z migracjami i healthcheckiem |
| `dev-frontend` | Uruchamia frontend lokalnie (bez Dockera) |
| `quality` | Lint + typy + testy dla backendu i frontendu |
| `quality-backend` / `quality-frontend` | To samo, tylko dla jednej strony |
| `cleanup` | Czyści cache (`.pytest_cache`, `.mypy_cache`, `.ruff_cache`, `__pycache__` itd.) |
| `cleanup-backend` / `cleanup-frontend` | To samo, tylko dla jednej strony |
| `venv` / `venv-stop` | Aktywuje / deaktywuje lokalne `.venv` backendu (PowerShell) |

---

## 🛠️ Stack Technologiczny

| Obszar                   | Technologie                                                          |
| :----------------------- | :------------------------------------------------------------------- |
| **Backend**              | Python, FastAPI, Pydantic v2, Structlog                              |
| **Baza & Storage**       | PostgreSQL, SQLAlchemy 2.0, Alembic, lokalny storage plików          |
| **Kolejka & Pracownicy** | Celery, Redis                                                        |
| **Przetwarzanie AI**     | `faster-whisper`, `sumy`, `KeyBERT`, `sentence-transformers`, FFmpeg |
| **Frontend**             | React, TypeScript, Zustand (zarządzanie stanem), shadcn/ui, Tailwind CSS |
| **Narzędzia & Jakość**   | Docker Compose, pytest, Ruff, mypy, GitHub Actions                   |

---

## 🗺️ Roadmapa

Szczegółowa specyfikacja techniczna oraz etapy wdrażania poszczególnych funkcji znajdują się w pliku [ROADMAP.md](./docs/architecture/planning/ROADMAP.md).

## 📚 Dokumentacja

Pełna dokumentacja projektu (architektura, koncepcja produktu, specyfikacje zadań) znajduje się w [docs/](./docs/).
