"""
=============================================================================
PCB Agent Server — api/routes/schematic.py
=============================================================================

OPIS:
    Router FastAPI obsługujący endpointy związane ze schematem elektrycznym:
    dodawanie komponentów (footprintów) do projektu PCB oraz tworzenie
    sieci elektrycznych (netów) łączących pady komponentów.

ZAWARTOŚĆ:
    Endpointy REST API:
    - POST /schematic/component
        Dodaje komponent (footprint z biblioteki KiCad) do płytki PCB
        w podanych współrzędnych. Wymaga: ref, footprint_lib, footprint_name.
        Opcjonalne: x_mm, y_mm (domyślnie 0,0).

    - POST /schematic/net
        Łączy dwa pady komponentów siecią elektryczną o podanej nazwie.
        Wymaga: ref_from, pad_from, ref_to, pad_to, net_name.

MODELE DANYCH (Pydantic):
    - ComponentRequest — dane wejściowe dla /schematic/component
    - NetRequest       — dane wejściowe dla /schematic/net

ZALEŻNOŚCI:
    - fastapi
    - api/pcb_engine.py (PCBEngine — instancja wstrzykiwana z main.py)

JAK JEST UŻYWANY W PROJEKCIE:
    Router jest rejestrowany w api/main.py przez:
        app.include_router(schematic_router, prefix="/schematic")
    Agent AI wywołuje te endpointy przez HTTP POST z argumentami
    wygenerowanymi przez LLM jako tool calls.

PRZYKŁAD WYWOŁANIA (curl):
    curl -X POST http://localhost:8000/schematic/component \
         -H "Content-Type: application/json" \
         -d '{"ref":"R1","footprint_lib":"Resistor_SMD",
              "footprint_name":"R_0805_2012Metric","x_mm":10,"y_mm":10}'

KONFIGURACJA (.env):
    Brak specyficznych zmiennych — konfiguracja przez PCBEngine.
=============================================================================
"""

# TODO: Implementacja w Fazie 1
# Patrz: pcb-ai-idea.md, sekcja "2. REST API — FastAPI Server"
