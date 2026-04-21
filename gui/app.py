"""
=============================================================================
PCB Agent Server — gui/app.py
=============================================================================

OPIS:
    Backend interfejsu graficznego PCB Agent Designer. Serwuje statyczne
    pliki HTML/JS/CSS (gui/static/), udostępnia endpoint /agent/run
    przyjmujący prompty od użytkownika i przekazujący je do agenta AI
    (agent/agent.py), a następnie zwraca wyniki do przeglądarki.
    Obsługuje też proxy dla podglądu PCB (przekazuje plik .kicad_pcb
    do KiCanvas wyświetlanego w przeglądarce).

ZAWARTOŚĆ:
    Tryby pracy (konfigurowane przez GUI_MODE w .env):
    - "browser"  — FastAPI serwuje statyczny index.html i otwiera
                   domyślną przeglądarkę użytkownika
    - "gradio"   — alternatywny interfejs Gradio z polem tekstowym
                   i przyciskiem generowania (bez KiCanvas)
    - "webview"  — natywne okno desktopowe przez PyWebView (brak
                   konieczności posiadania przeglądarki)

    Endpointy:
    - POST /agent/run      — przyjmuje {"prompt": "..."}, uruchamia
                             agenta i zwraca {"result": "..."}
    - GET  /export/preview — zwraca aktualny plik .kicad_pcb jako
                             FileResponse do podglądu w KiCanvas
    - GET  /               — serwuje index.html (tryb browser/webview)

ZALEŻNOŚCI:
    - fastapi, uvicorn (serwer HTTP)
    - python-dotenv
    - pywebview (opcjonalne, tryb webview)
    - gradio (opcjonalne, tryb gradio)
    - agent/agent.py (run_agent)

JAK JEST UŻYWANY W PROJEKCIE:
    Uruchamiany jako główny punkt wejściowy dla użytkownika końcowego.
    Integruje GUI z agentem i serwerem PCB w jednym miejscu.

JAK UŻYTKOWNIK MOŻE GO URUCHOMIĆ:
    # Uruchomienie GUI (tryb browser — domyślny):
    python gui/app.py

    # Lub przez uvicorn dla trybu webowego:
    uvicorn gui.app:app --host localhost --port 7860

    # GUI będzie dostępne pod:
    http://localhost:7860

WYMAGANIA WSTĘPNE:
    1. Uruchomiony PCB Tool Server: uvicorn api.main:app --port 8000
    2. Uruchomiony LM Studio z załadowanym modelem

KONFIGURACJA (.env):
    GUI_HOST         — adres serwera GUI
    GUI_PORT         — port serwera GUI
    GUI_MODE         — tryb interfejsu (browser | gradio | webview)
    GUI_AUTO_OPEN    — czy automatycznie otwierać przeglądarkę (true/false)
    PCB_API_BASE_URL — URL PCB Tool Server
    LLM_BASE_URL     — URL serwera LLM
=============================================================================
"""

# TODO: Implementacja w Fazie 3
# Patrz: pcb-ai-idea.md, sekcja "6. GUI — podgląd projektu w przeglądarce"
