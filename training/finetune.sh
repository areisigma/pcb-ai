#!/usr/bin/env bash
# =============================================================================
# PCB Agent Server — training/finetune.sh
# =============================================================================
#
# OPIS:
#   Skrypt do fine-tuningu modelu językowego na danych projektowania PCB.
#   Używa biblioteki Unsloth (szybki fine-tuning z LoRA/QLoRA) i frameworka
#   TRL (SFTTrainer). Wynikowy adapter LoRA jest eksportowany do formatu
#   GGUF do importu w LM Studio.
#
# ZAWARTOŚĆ:
#   1. Ładuje model bazowy (domyślnie Qwen2.5-Coder-7B) w trybie 4-bit
#   2. Dodaje adapter LoRA do warstw uwagi i projekcji
#   3. Trenuje na danych z training/dataset/pcb_samples.jsonl
#   4. Zapisuje adapter LoRA do ./pcb-model-lora/
#   5. Eksportuje model do formatu GGUF (q4_k_m) do ./pcb-model-gguf/
#
# WYMAGANIA SYSTEMOWE:
#   - GPU NVIDIA (min. RTX 3060 12GB VRAM dla modelu 7B w 4-bit)
#   - CUDA 12.x zainstalowana
#   - Python >= 3.10
#   - Zainstalowane zależności fine-tuningu:
#       pip install unsloth transformers trl datasets accelerate bitsandbytes
#
# JAK UŻYĆ:
#   1. Przygotuj dataset: training/dataset/pcb_samples.jsonl
#      (min. ~50-100 przykładów dla sensownych wyników)
#   2. Uruchom skrypt z katalogu pcb-agent-server/:
#       bash training/finetune.sh
#   3. Po zakończeniu zaimportuj plik GGUF do LM Studio:
#       Plik: ./pcb-model-gguf/*.gguf
#   4. W LM Studio załaduj model i zaktualizuj LLM_MODEL w .env
#
# KONFIGURACJA:
#   Zmień zmienne na początku skryptu lub ustaw je jako zmienne środowiskowe:
#     BASE_MODEL    — model bazowy Hugging Face (lub lokalny)
#     DATASET_PATH  — ścieżka do datasetu JSONL
#     OUTPUT_LORA   — katalog wyjściowy dla adaptera LoRA
#     OUTPUT_GGUF   — katalog wyjściowy dla pliku GGUF
#     EPOCHS        — liczba epok trenowania
#     BATCH_SIZE    — rozmiar batcha (zmniejsz przy braku VRAM)
#
# CZAS TRENOWANIA (orientacyjny, RTX 3060 12GB):
#   100 przykładów × 3 epoki ≈ 15-30 minut
#   1000 przykładów × 3 epoki ≈ 2-4 godziny
# =============================================================================

# TODO: Implementacja w Fazie 4
# Patrz: pcb-ai-idea.md, sekcja "5. Fine-tuning z Unsloth"

echo "Skrypt fine-tuningu PCB — implementacja w Fazie 4."
echo "Patrz: training/finetune.sh oraz dokumentacja projektu (README.md)."
