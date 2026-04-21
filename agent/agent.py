"""
=============================================================================
PCB Agent Server — agent/agent.py
=============================================================================

OPIS:
    Główna pętla agenta AI w architekturze ReAct (Reasoning + Acting).
    Łączy się z lokalnym lub zdalnym serwerem LLM (LM Studio / OpenAI API)
    i iteracyjnie wysyła prompty, odbiera tool calls (wywołania narzędzi
    w formacie JSON), przekazuje je do REST API serwera PCB i zwraca
    wyniki z powrotem do modelu — aż model zakończy projekt.

ZAWARTOŚĆ:
    - Definicja TOOLS: lista narzędzi dostępnych dla LLM (format OpenAI
      function calling), odpowiadających endpointom REST API:
        * place_component  → POST /schematic/component
        * connect_pads     → POST /schematic/net
        * move_component   → POST /layout/place
        * autoroute        → POST /layout/autoroute
        * export_gerber    → POST /export/gerber
        * export_kicad     → POST /export/kicad

    - Funkcja call_tool(name, args) — wykonuje wywołanie narzędzia
      przez HTTP do PCB Tool Server i zwraca wynik jako string JSON.

    - Funkcja run_agent(user_prompt, model) — główna pętla agenta:
        1. Wysyła prompt do LLM z definicją TOOLS
        2. Odbiera odpowiedź z ewentualnymi tool calls
        3. Wykonuje wszystkie tool calls równolegle przez REST API
        4. Dodaje wyniki do historii wiadomości
        5. Powtarza aż LLM odpowie bez tool calls (projekt gotowy)

    - Blok __main__: umożliwia uruchomienie agenta z linii poleceń
      z promptem jako argumentem.

ZALEŻNOŚCI:
    - openai (klient OpenAI-compatible API)
    - requests (wywołania HTTP do PCB Tool Server)
    - python-dotenv (wczytywanie .env)

JAK JEST UŻYWANY W PROJEKCIE:
    - Wywoływany bezpośrednio z CLI przez użytkownika.
    - Wywoływany przez GUI backend (gui/app.py) przez endpoint /agent/run.
    - Możliwe wywołanie jako moduł Python w skryptach.

JAK UŻYTKOWNIK MOŻE GO URUCHOMIĆ:
    # Uruchomienie z linii poleceń (wymaga działającego PCB Tool Server):
    python -m agent.agent "Zaprojektuj filtr RC 1kHz, SMD 0805, wyeksportuj Gerber"

    # Lub bezpośrednio:
    python agent/agent.py "Zaprojektuj wzmacniacz audio na NE5532"

WYMAGANIA WSTĘPNE:
    1. Uruchomiony PCB Tool Server: uvicorn api.main:app --port 8000
    2. Uruchomiony LM Studio z załadowanym modelem (lub inny serwer LLM)

KONFIGURACJA (.env):
    LLM_BASE_URL     — URL serwera LLM (np. http://localhost:1234/v1)
    LLM_API_KEY      — klucz API (dla LM Studio: dowolny ciąg)
    LLM_MODEL        — nazwa modelu do użycia
    LLM_TEMPERATURE  — temperatura generowania (zalecane: 0.1)
    LLM_MAX_TOKENS   — maksymalna długość odpowiedzi
    PCB_API_BASE_URL — URL serwera PCB Tool (np. http://localhost:8000)
    SAVE_TRAINING_SESSIONS   — czy zapisywać sesje do datasetu (true/false)
    TRAINING_DATASET_PATH    — ścieżka do pliku JSONL z danymi treningowymi
=============================================================================
"""

# TODO: Implementacja w Fazie 2
# Patrz: pcb-ai-idea.md, sekcja "3. Agent Orchestrator"
