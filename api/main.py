"""
=============================================================================
PCB Agent Server — api/main.py
=============================================================================

OPIS:
    Punkt wejściowy serwera REST API opartego na FastAPI. Inicjalizuje
    aplikację, rejestruje middleware CORS, tworzy globalną instancję
    PCBEngine i montuje wszystkie routery (schematic, layout, export).
    Udostępnia też endpointy diagnostyczne (/status) i reset (/reset).

ZAWARTOŚĆ:
    - Inicjalizacja aplikacji FastAPI
    - Konfiguracja CORS (Cross-Origin Resource Sharing) dla GUI
    - Globalna instancja PCBEngine (jeden projekt PCB na sesję serwera)
    - Rejestracja routerów z katalogu api/routes/
    - Endpoint GET /status — zwraca stan serwera i listę komponentów
    - Endpoint DELETE /reset — resetuje projekt PCB do pustego stanu

ZALEŻNOŚCI:
    - fastapi, uvicorn, pydantic
    - python-dotenv (wczytywanie .env)
    - api/pcb_engine.py (silnik KiCad)
    - api/routes/schematic.py, layout.py, export.py

JAK JEST UŻYWANY W PROJEKCIE:
    - Uruchamiany jako samodzielny serwer HTTP.
    - Agent AI (agent/agent.py) i GUI (gui/app.py) komunikują się z nim
      przez HTTP REST.

JAK UŻYTKOWNIK MOŻE GO URUCHOMIĆ:
    # Z katalogu pcb-agent-server/:
    uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

    # Dokumentacja API (Swagger UI) dostępna pod:
    http://localhost:8000/docs

    # Alternatywna dokumentacja (ReDoc):
    http://localhost:8000/redoc

KONFIGURACJA (.env):
    PCB_API_HOST   — adres nasłuchiwania serwera
    PCB_API_PORT   — port nasłuchiwania serwera
    LOG_LEVEL      — poziom logowania (DEBUG/INFO/WARNING/ERROR)
=============================================================================
"""

# TODO: Implementacja w Fazie 1
# Patrz: pcb-ai-idea.md, sekcja "2. REST API — FastAPI Server"
