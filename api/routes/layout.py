"""
=============================================================================
PCB Agent Server — api/routes/layout.py
=============================================================================

OPIS:
    Router FastAPI obsługujący endpointy związane z rozmieszczeniem
    i trasowaniem komponentów na płytce PCB (layout).

ZAWARTOŚĆ:
    Endpointy REST API:
    - POST /layout/place
        Przesuwa istniejący komponent (już dodany przez /schematic/component)
        na nową pozycję na płytce. Umożliwia ręczną korektę rozmieszczenia.
        Wymaga: ref, x_mm, y_mm.
        Opcjonalne: rotation (obrót w stopniach, domyślnie 0).

    - POST /layout/autoroute
        Uruchamia automatyczne trasowanie ścieżek przez FreeRouting CLI.
        Zapisuje plik tymczasowy, wywołuje FreeRouting, wczytuje wynik.
        Wymaga zainstalowanego FreeRouting (patrz FREEROUTING_PATH w .env).

MODELE DANYCH (Pydantic):
    - PlaceRequest     — dane wejściowe dla /layout/place
    - AutorouteRequest — opcjonalne parametry dla /layout/autoroute

ZALEŻNOŚCI:
    - fastapi
    - api/pcb_engine.py (PCBEngine)
    - FreeRouting CLI (zewnętrzny, opcjonalny — patrz .env)

JAK JEST UŻYWANY W PROJEKCIE:
    Router jest rejestrowany w api/main.py przez:
        app.include_router(layout_router, prefix="/layout")
    Agent AI może wywołać /layout/autoroute po umieszczeniu wszystkich
    komponentów i zdefiniowaniu sieci, aby automatycznie wytrasować płytkę.

PRZYKŁAD WYWOŁANIA (curl):
    # Przesuń komponent:
    curl -X POST http://localhost:8000/layout/place \
         -H "Content-Type: application/json" \
         -d '{"ref":"R1","x_mm":15.5,"y_mm":20.0,"rotation":90}'

    # Uruchom autorouter:
    curl -X POST http://localhost:8000/layout/autoroute

KONFIGURACJA (.env):
    FREEROUTING_PATH  — ścieżka do FreeRouting CLI (wymagana dla autoroute)
    TEMP_DIR          — katalog dla plików tymczasowych
=============================================================================
"""

# TODO: Implementacja w Fazie 1-2
# Patrz: pcb-ai-idea.md, sekcja "2. REST API — FastAPI Server"
