"""
=============================================================================
PCB Agent Server — api/pcb_engine.py
=============================================================================

OPIS:
    Główny silnik operacji PCB. Wrapper na KiCad Python API (moduł pcbnew),
    który enkapsuluje całą logikę manipulacji projektem PCB: umieszczanie
    komponentów (footprintów), tworzenie sieci elektrycznych, uruchamianie
    autoroutera FreeRouting oraz eksport do formatów produkcyjnych.

ZAWARTOŚĆ:
    - Klasa PCBEngine — zarządza jednym projektem PCB w pamięci
    - Metody: place_component, connect_pads, auto_route, export_gerber,
              export_kicad

ZALEŻNOŚCI:
    - pcbnew (KiCad Python API — NIE instaluj przez pip, pochodzi z KiCad)
    - python-dotenv (wczytywanie .env)
    - FreeRouting CLI (opcjonalne, dla auto_route)

JAK JEST UŻYWANY W PROJEKCIE:
    - Importowany przez api/main.py, który tworzy jedną globalną instancję
      PCBEngine i udostępnia jej metody przez REST API.
    - Nie jest wywoływany bezpośrednio przez użytkownika ani agenta AI.

JAK UŻYTKOWNIK MOŻE GO UŻYĆ:
    - Pośrednio — przez wywołania REST API (FastAPI) lub przez agenta AI.
    - Bezpośrednio — możliwy import w skryptach Python do testów:
        from api.pcb_engine import PCBEngine
        engine = PCBEngine()
        engine.place_component("R1", "Resistor_SMD", "R_0805_2012Metric", 10, 10)

KONFIGURACJA (.env):
    KICAD_FOOTPRINT_PATH  — ścieżka do bibliotek footprintów KiCad
    KICAD_SYMBOL_PATH     — ścieżka do bibliotek symboli KiCad
    FREEROUTING_PATH      — ścieżka do pliku wykonywalnego FreeRouting
    GERBER_OUTPUT_DIR     — domyślny katalog eksportu Gerber
    KICAD_OUTPUT_DIR      — domyślny katalog eksportu KiCad
    TEMP_DIR              — katalog plików tymczasowych (dla routingu)
=============================================================================
"""

# TODO: Implementacja w Fazie 1
# Patrz: pcb-ai-idea.md, sekcja "1. KiCad Engine — wrapper Python API"
