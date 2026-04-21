"""
=============================================================================
PCB Agent Server — api/routes/export.py
=============================================================================

OPIS:
    Router FastAPI obsługujący endpointy eksportu projektu PCB do formatów
    produkcyjnych i edycyjnych. Umożliwia wygenerowanie plików Gerber
    (do zamówienia produkcji w zakładach PCB) oraz pliku .kicad_pcb
    (do dalszej edycji w KiCad).

ZAWARTOŚĆ:
    Endpointy REST API:
    - POST /export/gerber
        Generuje kompletny zestaw plików Gerber dla wszystkich warstw płytki:
        F.Cu, B.Cu, F.SilkS, B.SilkS, F.Mask, B.Mask, Edge.Cuts
        oraz plik wiertła (Excellon drill).
        Opcjonalne: output_dir (domyślnie z .env: GERBER_OUTPUT_DIR).

    - POST /export/kicad
        Zapisuje projekt w formacie .kicad_pcb do edycji w KiCad.
        Opcjonalne: path (domyślnie z .env: KICAD_OUTPUT_DIR).

    - GET /export/preview
        Zwraca aktualny plik .kicad_pcb jako odpowiedź HTTP do podglądu
        w KiCanvas (komponent Web w GUI). Używany przez frontend GUI.

MODELE DANYCH (Pydantic):
    - ExportGerberRequest — opcjonalne parametry dla /export/gerber
    - ExportKicadRequest  — opcjonalne parametry dla /export/kicad

ZALEŻNOŚCI:
    - fastapi
    - api/pcb_engine.py (PCBEngine)

JAK JEST UŻYWANY W PROJEKCIE:
    Router jest rejestrowany w api/main.py przez:
        app.include_router(export_router, prefix="/export")
    Agent AI wywołuje /export/gerber lub /export/kicad jako ostatni krok
    po zaprojektowaniu i wytrasowaniu płytki.
    GUI pobiera /export/preview do odświeżenia podglądu KiCanvas.

PRZYKŁAD WYWOŁANIA (curl):
    # Eksport Gerber:
    curl -X POST http://localhost:8000/export/gerber \
         -H "Content-Type: application/json" \
         -d '{"output_dir":"./exports/gerber/moj-projekt"}'

    # Eksport KiCad:
    curl -X POST http://localhost:8000/export/kicad \
         -H "Content-Type: application/json" \
         -d '{"path":"./exports/kicad/moj-projekt.kicad_pcb"}'

KONFIGURACJA (.env):
    GERBER_OUTPUT_DIR  — domyślny katalog eksportu Gerber
    KICAD_OUTPUT_DIR   — domyślny katalog eksportu KiCad
=============================================================================
"""

# TODO: Implementacja w Fazie 1
# Patrz: pcb-ai-idea.md, sekcja "2. REST API — FastAPI Server"
