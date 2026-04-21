# PCB Agent Designer

Lokalny agent AI do projektowania płytek PCB na podstawie opisu słownego. Agent używa modelu językowego (LLM) do interpretacji poleceń i automatycznego rozmieszczania komponentów, łączenia sieci elektrycznych i eksportu gotowych projektów do formatów produkcyjnych.

---

## Możliwości projektu

- **Projektowanie przez opis słowny** — opisz projekt PCB po polsku lub angielsku, agent zaprojektuje płytkę
- **Automatyczne rozmieszczanie komponentów** — footprinty KiCad (SMD, THT) z bibliotek standardowych
- **Tworzenie sieci elektrycznych** — łączenie padów komponentów w sieci (GND, VCC, sygnały)
- **Automatyczny routing** — opcjonalne trasowanie ścieżek przez FreeRouting
- **Eksport Gerber** — kompletny zestaw plików do zamówienia produkcji (JLCPCB, PCBWay i in.)
- **Eksport KiCad** — plik `.kicad_pcb` do dalszej edycji w KiCad
- **Podgląd w przeglądarce** — wizualizacja projektu PCB przez KiCanvas (Web Component)
- **REST API** — każda operacja dostępna przez HTTP, możliwa integracja z innymi narzędziami
- **Fine-tuning** — możliwość wytrenowania własnego modelu na zebranych projektach PCB
- **Tryb lokalny lub zdalny** — serwer LLM i API można uruchomić lokalnie lub na serwerze

---

## Architektura systemu

```
Użytkownik (GUI / CLI)
        │ prompt tekstowy
        ▼
LM Studio (lokalny LLM, port 1234)
        │ function calls (JSON / tool calls)
        ▼
Agent Orchestrator (agent/agent.py)
        │ HTTP REST
        ▼
PCB Tool Server (api/main.py — FastAPI, port 8000)
        │ Python API
        ▼
KiCad Python API (pcbnew)
```

---

## Wymagania systemowe

### Oprogramowanie wymagane

| Składnik | Wersja | Uwagi |
|---|---|---|
| Python | >= 3.10 | |
| KiCad | >= 7.0 | Z włączonym Python scripting |
| LM Studio | >= 0.3.x | Serwer LLM z OpenAI-compatible API |

### Opcjonalne

| Składnik | Uwagi |
|---|---|
| FreeRouting | Autorouter ścieżek PCB |
| NVIDIA GPU + CUDA 12.x | Tylko do fine-tuningu modelu |

### Zasoby sprzętowe

- **RAM:** min. 8 GB (16 GB zalecane przy modelu 7B)
- **VRAM (GPU):** min. 6 GB dla modelu 7B w trybie Q4 (tylko LM Studio)
- **Dysk:** ~10 GB wolnego miejsca (model LLM ~4-5 GB)

---

## Instalacja i konfiguracja

### Krok 1 — Zainstaluj KiCad

Pobierz i zainstaluj KiCad >= 7.0 ze strony: https://www.kicad.org/download/

**Ważne:** podczas instalacji upewnij się, że opcja **Python Scripting** jest włączona.

Po instalacji zweryfikuj dostępność `pcbnew`:

```bash
# Windows — uruchom w shellu KiCad lub z właściwym PYTHONPATH:
"C:\Program Files\KiCad\7.0\bin\python.exe" -c "import pcbnew; print(pcbnew.GetBuildVersion())"

# Linux:
python3 -c "import pcbnew; print(pcbnew.GetBuildVersion())"
```

Jeśli `import pcbnew` nie działa, dodaj katalog KiCad do `PYTHONPATH`:

```bash
# Windows (PowerShell):
$env:PYTHONPATH = "C:\Program Files\KiCad\7.0\bin"

# Linux:
export PYTHONPATH="/usr/lib/kicad/lib/python3/dist-packages:$PYTHONPATH"
```

### Krok 2 — Zainstaluj LM Studio

1. Pobierz LM Studio ze strony: https://lmstudio.ai/
2. Zainstaluj i uruchom aplikację
3. W zakładce **Discover** wyszukaj i pobierz model:
   - **Zalecany:** `Qwen2.5-Coder-7B-Instruct` (GGUF Q4_K_M, ~4.5 GB)
   - Alternatywy: `Llama-3.1-8B-Instruct`, `Mistral-7B-Instruct-v0.3`
4. Załaduj model (przycisk Load)
5. Włącz serwer lokalny: zakładka **Local Server** → Start Server
   - Domyślny port: **1234**
   - Upewnij się, że opcja **Enable CORS** jest włączona

### Krok 3 — Sklonuj projekt i zainstaluj zależności Python

```bash
git clone <URL-repozytorium>
cd pcb-agent-server
```

Utwórz i aktywuj wirtualne środowisko Python:

```bash
# Windows:
python -m venv .venv
.venv\Scripts\activate

# Linux / macOS:
python3 -m venv .venv
source .venv/bin/activate
```

Zainstaluj zależności:

```bash
pip install -r requirements.txt
```

### Krok 4 — Skonfiguruj plik .env

Skopiuj plik szablonowy i edytuj go:

```bash
# Windows:
copy .env.example .env

# Linux / macOS:
cp .env.example .env
```

Otwórz `.env` w edytorze i ustaw:

```dotenv
# Ścieżka do bibliotek KiCad (dostosuj do swojego systemu):
# Windows:
KICAD_FOOTPRINT_PATH=C:\Program Files\KiCad\7.0\share\kicad\footprints

# Linux:
# KICAD_FOOTPRINT_PATH=/usr/share/kicad/footprints

# macOS:
# KICAD_FOOTPRINT_PATH=/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints

# Nazwa modelu załadowanego w LM Studio (musi być dokładnie taka sama):
LLM_MODEL=qwen2.5-coder-7b-instruct
```

Pozostałe wartości możesz pozostawić domyślne dla konfiguracji lokalnej.

### Krok 5 — (Opcjonalne) Zainstaluj FreeRouting

FreeRouting umożliwia automatyczne trasowanie ścieżek PCB.

1. Pobierz najnowsze wydanie: https://github.com/freerouting/freerouting/releases
2. Wypakuj archiwum
3. Ustaw ścieżkę w `.env`:
   ```dotenv
   FREEROUTING_PATH=C:\tools\freerouting\freerouting.exe
   ```

---

## Uruchomienie

### Opcja A — Pełny stack (GUI + serwer API)

Otwórz **dwa osobne terminale**:

**Terminal 1 — PCB Tool Server:**
```bash
cd pcb-agent-server
uvicorn api.main:app --host localhost --port 8000 --reload
```
Swagger UI dostępny pod: http://localhost:8000/docs

**Terminal 2 — GUI:**
```bash
cd pcb-agent-server
python gui/app.py
```
Interfejs dostępny pod: http://localhost:7860

### Opcja B — Tylko agent (CLI, bez GUI)

Wymaga uruchomionego PCB Tool Server (Terminal 1 jak wyżej):

```bash
cd pcb-agent-server
python -m agent.agent "Zaprojektuj filtr RC górnoprzepustowy 1kHz, SMD 0805, wyeksportuj Gerber"
```

### Opcja C — Tryb zdalny

Jeśli serwery API lub LLM działają na innej maszynie, zmień w `.env`:

```dotenv
DEPLOYMENT_MODE=remote
PCB_API_BASE_URL=http://192.168.1.100:8000
LLM_BASE_URL=http://192.168.1.100:1234/v1
```

---

## Dokumentacja API

Po uruchomieniu PCB Tool Server dokumentacja REST API dostępna jest pod:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### Główne endpointy

| Metoda | Endpoint | Opis |
|---|---|---|
| `POST` | `/schematic/component` | Dodaj komponent (footprint) do projektu |
| `POST` | `/schematic/net` | Połącz pady komponentów siecią |
| `POST` | `/layout/place` | Przesuń komponent na nową pozycję |
| `POST` | `/layout/autoroute` | Uruchom automatyczny routing |
| `POST` | `/export/gerber` | Eksportuj pliki Gerber |
| `POST` | `/export/kicad` | Eksportuj plik .kicad_pcb |
| `GET`  | `/export/preview` | Pobierz .kicad_pcb do podglądu |
| `GET`  | `/status` | Stan serwera i lista komponentów |
| `DELETE` | `/reset` | Resetuj projekt do stanu pustego |

---

## Konfiguracja — opis zmiennych .env

| Zmienna | Domyślna | Opis |
|---|---|---|
| `DEPLOYMENT_MODE` | `local` | Tryb: `local` lub `remote` |
| `PCB_API_HOST` | `localhost` | Adres serwera PCB API |
| `PCB_API_PORT` | `8000` | Port serwera PCB API |
| `PCB_API_BASE_URL` | `http://localhost:8000` | Pełny URL PCB API (nadpisuje host/port) |
| `LLM_HOST` | `localhost` | Adres serwera LLM |
| `LLM_PORT` | `1234` | Port serwera LLM (LM Studio) |
| `LLM_BASE_URL` | `http://localhost:1234/v1` | Pełny URL LLM API |
| `LLM_API_KEY` | `lm-studio` | Klucz API (LM Studio: dowolny ciąg) |
| `LLM_MODEL` | `qwen2.5-coder-7b-instruct` | Nazwa modelu do użycia |
| `LLM_TEMPERATURE` | `0.1` | Temperatura generowania (0.0–1.0) |
| `LLM_MAX_TOKENS` | `4096` | Maks. tokeny odpowiedzi |
| `KICAD_FOOTPRINT_PATH` | *(pusta)* | Ścieżka do bibliotek footprintów |
| `KICAD_SYMBOL_PATH` | *(pusta)* | Ścieżka do bibliotek symboli |
| `KICAD_VERSION` | `7` | Wersja KiCad (7 lub 8) |
| `FREEROUTING_PATH` | *(pusta)* | Ścieżka do FreeRouting (opcjonalne) |
| `GERBER_OUTPUT_DIR` | `./exports/gerber` | Katalog eksportu Gerber |
| `KICAD_OUTPUT_DIR` | `./exports/kicad` | Katalog eksportu KiCad |
| `TEMP_DIR` | `./exports/tmp` | Katalog plików tymczasowych |
| `GUI_HOST` | `localhost` | Adres serwera GUI |
| `GUI_PORT` | `7860` | Port serwera GUI |
| `GUI_MODE` | `browser` | Tryb GUI: `browser`, `gradio`, `webview` |
| `GUI_AUTO_OPEN` | `true` | Auto-otwieranie przeglądarki |
| `LOG_LEVEL` | `INFO` | Poziom logowania |
| `LOG_TO_FILE` | `false` | Zapis logów do pliku |
| `SAVE_TRAINING_SESSIONS` | `false` | Auto-zapis sesji do datasetu |
| `TRAINING_DATASET_PATH` | `./training/dataset/pcb_samples.jsonl` | Ścieżka datasetu |

---

## Fine-tuning modelu (Faza 4)

Fine-tuning pozwala wytrenować własny model specjalizowany w projektowaniu PCB, co znacząco poprawia jakość i szybkość generowania projektów.

### Wymagania do fine-tuningu

- GPU NVIDIA: min. **RTX 3060 12 GB VRAM** (dla modelu 7B w 4-bit)
- CUDA 12.x
- Dodatkowe pakiety Python:

```bash
pip install unsloth transformers trl datasets accelerate bitsandbytes
```

### Zbieranie danych

Ustaw w `.env`:
```dotenv
SAVE_TRAINING_SESSIONS=true
```

Każda udana sesja agenta zostanie automatycznie zapisana do `training/dataset/pcb_samples.jsonl`. Zbierz minimum 100 przykładów przed pierwszym treningiem.

### Uruchomienie fine-tuningu

```bash
cd pcb-agent-server
bash training/finetune.sh
```

Po zakończeniu:
1. Skopiuj plik `.gguf` z `training/pcb-model-gguf/` do LM Studio
2. Załaduj model w LM Studio
3. Zaktualizuj `LLM_MODEL` w `.env`

---

## Rekomendowane modele LLM

| Model | Rozmiar | VRAM | Uwagi |
|---|---|---|---|
| `Qwen2.5-Coder-7B-Instruct` | 7B | ~6 GB | **Zalecany** — świetny w JSON tool calls |
| `Llama-3.1-8B-Instruct` | 8B | ~6 GB | Dobry ogólny, gorszy w JSON |
| `Mistral-7B-Instruct-v0.3` | 7B | ~5 GB | Solidny, obsługuje function calling |
| `DeepSeek-Coder-V2-Lite` | 16B | ~12 GB | Najlepszy jakościowo, wymaga więcej VRAM |

---

## Struktura projektu

```
pcb-agent-server/
├── .env                        # Konfiguracja środowiska (nie commitować!)
├── .env.example                # Szablon konfiguracji
├── .gitignore
├── requirements.txt
├── README.md
│
├── api/                        # PCB Tool Server (FastAPI)
│   ├── __init__.py
│   ├── main.py                 # Punkt wejściowy serwera, rejestracja routerów
│   ├── pcb_engine.py           # Wrapper na KiCad pcbnew API
│   └── routes/
│       ├── __init__.py
│       ├── schematic.py        # POST /schematic/component, /schematic/net
│       ├── layout.py           # POST /layout/place, /layout/autoroute
│       └── export.py           # POST /export/gerber, /export/kicad
│
├── agent/                      # Agent AI (LLM + tool calls)
│   ├── __init__.py
│   └── agent.py                # Pętla ReAct z obsługą tool calls
│
├── gui/                        # Interfejs graficzny
│   ├── __init__.py
│   ├── app.py                  # Backend GUI (FastAPI + serwer statyczny)
│   └── static/
│       └── index.html          # Frontend z KiCanvas do podglądu PCB
│
├── training/                   # Fine-tuning modelu
│   ├── finetune.sh             # Skrypt trenowania z Unsloth
│   └── dataset/
│       └── pcb_samples.jsonl   # Dataset treningowy (format chat JSONL)
│
├── exports/                    # Wygenerowane pliki PCB
│   ├── gerber/                 # Pliki Gerber (produkcja)
│   ├── kicad/                  # Pliki .kicad_pcb (edycja)
│   └── tmp/                    # Pliki tymczasowe
│
└── logs/                       # Logi aplikacji (jeśli LOG_TO_FILE=true)
```

---

## Plan wdrożenia

```
Faza 1 — Fundament
├── Zainstaluj KiCad + sprawdź dostęp do pcbnew Python API
├── Zaimplementuj PCBEngine (api/pcb_engine.py)
├── Uruchom FastAPI server, przetestuj przez Swagger UI
└── Zaimplementuj api/routes/ (schematic, layout, export)

Faza 2 — Agent
├── Pobierz Qwen2.5-Coder-7B do LM Studio
├── Zaimplementuj agent/agent.py z tool calls
└── Przetestuj: filtr RC, dzielnik napięcia, LED+rezystor

Faza 3 — GUI
├── Zaimplementuj gui/app.py (backend + serwer statyczny)
├── Zaimplementuj gui/static/index.html z KiCanvas
└── Podgląd na żywo podczas generowania projektu

Faza 4 — Fine-tuning (po ~100 przykładach)
├── Zbieraj udane sesje (SAVE_TRAINING_SESSIONS=true)
├── Uruchom finetune.sh (RTX 3060 12GB+)
├── Eksportuj model do GGUF → import do LM Studio
└── Porównaj jakość z modelem bazowym

Faza 5 — Rozbudowa
├── Obsługa schematów (KiCad schemat API)
├── Automatyczne DRC (Design Rule Check)
├── Integracja z JLCPCB API (automatyczne zamówienia)
└── Baza wiedzy komponentów (wyszukiwarka footprintów)
```

---

## Przydatne zasoby

- [KiCad Python Scripting](https://docs.kicad.org/8.0/en/scripting/pcbnew.html)
- [KiCanvas Web Component](https://kicanvas.org/)
- [LM Studio](https://lmstudio.ai/)
- [LM Studio Docs](https://lmstudio.ai/docs)
- [FreeRouting](https://github.com/freerouting/freerouting)
- [Unsloth Fine-tuning](https://github.com/unslothai/unsloth)
- [OpenAI Function Calling](https://platform.openai.com/docs/guides/function-calling)
- [FastAPI](https://fastapi.tiangolo.com/)
