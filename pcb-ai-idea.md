# PCB Design Agent — Dokumentacja Koncepcyjna

> Data: 2026-04-21  
> Status: Koncepcja / Faza projektowa

---

## Cel projektu

Stworzenie lokalnego agenta AI zdolnego do projektowania płytek PCB na podstawie opisu słownego użytkownika. Agent korzysta z własnej aplikacji narzędziowej, która oferuje:

- REST API do manipulacji schematem i layoutem PCB
- Interfejs graficzny z podglądem projektu w czasie rzeczywistym
- Eksport do formatów **Gerber** (produkcja) oraz **KiCad** (edycja)

---

## Architektura systemu

```
┌──────────────────────────────────────────────────────────┐
│                    Użytkownik (GUI / CLI)                │
└───────────────────────────┬──────────────────────────────┘
                            │ prompt tekstowy
                            ▼
┌──────────────────────────────────────────────────────────┐
│              LM Studio (lokalny LLM, port 1234)          │
│           OpenAI-compatible API / tool calls             │
└───────────────────────────┬──────────────────────────────┘
                            │ function calls (JSON)
                            ▼
┌──────────────────────────────────────────────────────────┐
│              Agent Orchestrator (Python)                 │
│           parsuje tool calls, wywołuje API               │
└───────────────────────────┬──────────────────────────────┘
                            │ HTTP REST
                            ▼
┌──────────────────────────────────────────────────────────┐
│              PCB Tool Server (FastAPI)                   │
│   /schematic  /layout  /export/gerber  /export/kicad     │
└───────────────────────────┬──────────────────────────────┘
                            │ Python API
                            ▼
┌──────────────────────────────────────────────────────────┐
│              KiCad Python API (pcbnew)                   │
│         .kicad_pcb  .kicad_sch  Gerber layers            │
└──────────────────────────────────────────────────────────┘
```

---

## Struktura projektu

```
pcb-agent-server/
├── api/
│   ├── routes/
│   │   ├── schematic.py      # POST /schematic/component, /schematic/net
│   │   ├── layout.py         # POST /layout/place, /layout/route
│   │   └── export.py         # GET /export/gerber, /export/kicad
│   ├── pcb_engine.py         # wrapper na KiCad Python API
│   └── main.py               # FastAPI entry point
├── agent/
│   └── agent.py              # pętla agenta z tool calls → LM Studio
├── gui/
│   ├── app.py                # backend GUI (PyWebView / Gradio)
│   └── static/
│       └── index.html        # podgląd PCB przez KiCanvas Web Component
├── training/
│   ├── dataset/
│   │   └── pcb_samples.jsonl # dane treningowe w formacie chat JSONL
│   └── finetune.sh           # skrypt fine-tuningu z Unsloth
├── exports/
│   ├── gerber/               # wygenerowane pliki produkcyjne
│   └── kicad/                # wygenerowane pliki .kicad_pcb
└── requirements.txt
```

---

## 1. KiCad Engine — wrapper Python API

Plik: `api/pcb_engine.py`

```python
import pcbnew
import os

class PCBEngine:
    """Wrapper na KiCad pcbnew API — zarządza jednym projektem PCB."""

    def __init__(self):
        self.board = pcbnew.CreateEmptyBoard()
        self.components = {}

    def place_component(self, ref: str, footprint_lib: str, footprint_name: str,
                        x_mm: float, y_mm: float) -> dict:
        """Umieszcza footprint na płytce w podanych współrzędnych."""
        fp = pcbnew.FootprintLoad(footprint_lib, footprint_name)
        if not fp:
            raise ValueError(f"Nie znaleziono footprint: {footprint_lib}:{footprint_name}")

        fp.SetReference(ref)
        pos = pcbnew.VECTOR2I(pcbnew.FromMM(x_mm), pcbnew.FromMM(y_mm))
        fp.SetPosition(pos)
        self.board.Add(fp)
        self.components[ref] = fp
        return {"status": "ok", "ref": ref, "x": x_mm, "y": y_mm}

    def connect_pads(self, ref_from: str, pad_from: str,
                     ref_to: str, pad_to: str, net_name: str) -> dict:
        """Tworzy net i przypisuje pady do sieci."""
        netinfo = self.board.FindNet(net_name)
        if not netinfo:
            netinfo = pcbnew.NETINFO_ITEM(self.board, net_name)
            self.board.Add(netinfo)

        for ref, pad_num in [(ref_from, pad_from), (ref_to, pad_to)]:
            fp = self.components.get(ref)
            if fp:
                for pad in fp.Pads():
                    if pad.GetNumber() == pad_num:
                        pad.SetNet(netinfo)
        return {"status": "ok", "net": net_name}

    def auto_route(self) -> dict:
        """Uruchamia autorouter FreeRouting przez CLI (jeśli zainstalowany)."""
        import subprocess
        self.board.Save("/tmp/pcb_to_route.kicad_pcb")
        result = subprocess.run(
            ["freerouting", "-de", "/tmp/pcb_to_route.kicad_pcb",
             "-do", "/tmp/pcb_routed.kicad_pcb"],
            capture_output=True, text=True
        )
        if result.returncode == 0:
            self.board = pcbnew.LoadBoard("/tmp/pcb_routed.kicad_pcb")
        return {"status": "ok" if result.returncode == 0 else "error",
                "log": result.stdout}

    def export_gerber(self, output_dir: str) -> dict:
        """Eksportuje wszystkie warstwy produkcyjne do formatu Gerber."""
        os.makedirs(output_dir, exist_ok=True)
        pctl = pcbnew.PLOT_CONTROLLER(self.board)
        popt = pctl.GetPlotOptions()
        popt.SetOutputDirectory(output_dir)
        popt.SetPlotFrameRef(False)
        popt.SetUseGerberX2format(True)

        layers = [
            ("F.Cu",    pcbnew.F_Cu,        "front copper"),
            ("B.Cu",    pcbnew.B_Cu,        "back copper"),
            ("F.SilkS", pcbnew.F_SilkS,     "front silkscreen"),
            ("B.SilkS", pcbnew.B_SilkS,     "back silkscreen"),
            ("F.Mask",  pcbnew.F_Mask,      "front soldermask"),
            ("B.Mask",  pcbnew.B_Mask,      "back soldermask"),
            ("Edge.Cuts", pcbnew.Edge_Cuts, "board outline"),
        ]

        files = []
        for name, layer_id, _ in layers:
            pctl.SetLayer(layer_id)
            pctl.OpenPlotfile(name, pcbnew.PLOT_FORMAT_GERBER, name)
            pctl.PlotLayer()
            pctl.ClosePlot()
            files.append(os.path.join(output_dir, f"{name}.gbr"))

        # Drill file
        drl_writer = pcbnew.EXCELLON_WRITER(self.board)
        drl_writer.SetOptions(False, True, pcbnew.VECTOR2I(0, 0), True)
        drl_writer.CreateDrillandMapFileset(output_dir)
        files.append(os.path.join(output_dir, "drill.drl"))

        return {"status": "ok", "files": files, "output_dir": output_dir}

    def export_kicad(self, path: str) -> dict:
        """Zapisuje projekt w formacie KiCad (.kicad_pcb)."""
        self.board.Save(path)
        return {"status": "ok", "path": path}
```

---

## 2. REST API — FastAPI Server

Plik: `api/main.py`

```python
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pcb_engine import PCBEngine

app = FastAPI(title="PCB Agent Tool Server", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

engine = PCBEngine()

# --- Modele danych ---

class ComponentRequest(BaseModel):
    ref: str
    footprint_lib: str
    footprint_name: str
    x_mm: float = 0.0
    y_mm: float = 0.0

class NetRequest(BaseModel):
    ref_from: str
    pad_from: str
    ref_to: str
    pad_to: str
    net_name: str

class ExportRequest(BaseModel):
    output_dir: str = "./exports/gerber"

class KicadExportRequest(BaseModel):
    path: str = "./exports/kicad/project.kicad_pcb"

# --- Endpointy ---

@app.post("/schematic/component")
def add_component(req: ComponentRequest):
    try:
        return engine.place_component(
            req.ref, req.footprint_lib, req.footprint_name, req.x_mm, req.y_mm
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/schematic/net")
def add_net(req: NetRequest):
    return engine.connect_pads(req.ref_from, req.pad_from, req.ref_to, req.pad_to, req.net_name)

@app.post("/layout/autoroute")
def autoroute():
    return engine.auto_route()

@app.post("/export/gerber")
def export_gerber(req: ExportRequest):
    return engine.export_gerber(req.output_dir)

@app.post("/export/kicad")
def export_kicad(req: KicadExportRequest):
    return engine.export_kicad(req.path)

@app.get("/status")
def status():
    return {"status": "running", "components": list(engine.components.keys())}

@app.delete("/reset")
def reset_board():
    global engine
    engine = PCBEngine()
    return {"status": "reset"}
```

---

## 3. Agent Orchestrator

Plik: `agent/agent.py`

```python
import json
import requests
from openai import OpenAI

# LM Studio działa na porcie 1234 z OpenAI-compatible API
client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")
PCB_API = "http://localhost:8000"

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "place_component",
            "description": "Umieść komponent elektroniczny (footprint) na płytce PCB",
            "parameters": {
                "type": "object",
                "properties": {
                    "ref":           {"type": "string", "description": "Oznaczenie referencyjne, np. R1, C2, U1"},
                    "footprint_lib": {"type": "string", "description": "Biblioteka KiCad, np. Resistor_SMD"},
                    "footprint_name":{"type": "string", "description": "Nazwa footprint, np. R_0805_2012Metric"},
                    "x_mm":          {"type": "number", "description": "Pozycja X w milimetrach"},
                    "y_mm":          {"type": "number", "description": "Pozycja Y w milimetrach"}
                },
                "required": ["ref", "footprint_lib", "footprint_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "connect_pads",
            "description": "Połącz pady dwóch komponentów siecią elektryczną",
            "parameters": {
                "type": "object",
                "properties": {
                    "ref_from":  {"type": "string"},
                    "pad_from":  {"type": "string", "description": "Numer pada, np. '1'"},
                    "ref_to":    {"type": "string"},
                    "pad_to":    {"type": "string"},
                    "net_name":  {"type": "string", "description": "Nazwa sieci, np. GND, VCC, NET_RC1"}
                },
                "required": ["ref_from", "pad_from", "ref_to", "pad_to", "net_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "export_gerber",
            "description": "Eksportuj gotowy projekt PCB do plików Gerber (produkcja)",
            "parameters": {
                "type": "object",
                "properties": {
                    "output_dir": {"type": "string", "description": "Katalog wyjściowy"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "export_kicad",
            "description": "Zapisz projekt w formacie KiCad (.kicad_pcb)",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Ścieżka do pliku .kicad_pcb"}
                }
            }
        }
    }
]

def call_tool(name: str, args: dict) -> str:
    """Wykonuje wywołanie narzędzia przez REST API."""
    endpoint_map = {
        "place_component": "/schematic/component",
        "connect_pads":    "/schematic/net",
        "export_gerber":   "/export/gerber",
        "export_kicad":    "/export/kicad",
    }
    url = PCB_API + endpoint_map[name]
    response = requests.post(url, json=args, timeout=30)
    return json.dumps(response.json(), ensure_ascii=False)

def run_agent(user_prompt: str, model: str = "your-pcb-model") -> str:
    """Główna pętla agenta ReAct — wysyła prompt, obsługuje tool calls."""
    messages = [
        {
            "role": "system",
            "content": (
                "Jesteś ekspertem od projektowania PCB. Projektujesz płytki elektroniczne "
                "używając narzędzi do umieszczania komponentów, łączenia sieci i eksportu. "
                "Zawsze sprawdzaj poprawność połączeń przed eksportem."
            )
        },
        {"role": "user", "content": user_prompt}
    ]

    while True:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0.1
        )

        msg = response.choices[0].message
        messages.append(msg)

        if not msg.tool_calls:
            # Agent skończył — zwróć odpowiedź tekstową
            return msg.content

        # Obsłuż wszystkie tool calls w tej rundzie
        for call in msg.tool_calls:
            args = json.loads(call.function.arguments)
            result = call_tool(call.function.name, args)
            print(f"[tool] {call.function.name}({args}) → {result}")
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": result
            })


if __name__ == "__main__":
    import sys
    prompt = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else (
        "Zaprojektuj filtr RC górnoprzepustowy na 1kHz z rezystorem 10k "
        "i kondensatorem dobierz wartość, użyj obudów SMD 0805. Wyeksportuj do Gerber."
    )
    print(run_agent(prompt))
```

---

## 4. Dataset treningowy (format fine-tuningu)

Plik: `training/dataset/pcb_samples.jsonl`

```jsonl
{"messages": [{"role": "user", "content": "Zaprojektuj filtr RC górnoprzepustowy 1kHz, SMD 0805, wyeksportuj Gerber"}, {"role": "assistant", "content": null, "tool_calls": [{"id": "call_1", "type": "function", "function": {"name": "place_component", "arguments": "{\"ref\": \"R1\", \"footprint_lib\": \"Resistor_SMD\", \"footprint_name\": \"R_0805_2012Metric\", \"x_mm\": 10.0, \"y_mm\": 10.0}"}}]}, {"role": "tool", "tool_call_id": "call_1", "content": "{\"status\": \"ok\", \"ref\": \"R1\"}"}, {"role": "assistant", "content": null, "tool_calls": [{"id": "call_2", "type": "function", "function": {"name": "place_component", "arguments": "{\"ref\": \"C1\", \"footprint_lib\": \"Capacitor_SMD\", \"footprint_name\": \"C_0805_2012Metric\", \"x_mm\": 20.0, \"y_mm\": 10.0}"}}]}, {"role": "tool", "tool_call_id": "call_2", "content": "{\"status\": \"ok\", \"ref\": \"C1\"}"}, {"role": "assistant", "content": null, "tool_calls": [{"id": "call_3", "type": "function", "function": {"name": "connect_pads", "arguments": "{\"ref_from\": \"R1\", \"pad_from\": \"2\", \"ref_to\": \"C1\", \"pad_to\": \"1\", \"net_name\": \"NET_RC\"}"}}]}, {"role": "tool", "tool_call_id": "call_3", "content": "{\"status\": \"ok\", \"net\": \"NET_RC\"}"}, {"role": "assistant", "content": null, "tool_calls": [{"id": "call_4", "type": "function", "function": {"name": "export_gerber", "arguments": "{\"output_dir\": \"./exports/gerber\"}"}}]}, {"role": "tool", "tool_call_id": "call_4", "content": "{\"status\": \"ok\", \"files\": [\"F.Cu.gbr\", \"B.Cu.gbr\", \"Edge.Cuts.gbr\"]}"}, {"role": "assistant", "content": "Projekt filtru RC górnoprzepustowego 1kHz został zaprojektowany i wyeksportowany. Użyłem R=10kΩ i C=15.9nF (f=1/(2π·RC)≈1kHz). Pliki Gerber gotowe w ./exports/gerber/."}]}
```

---

## 5. Fine-tuning z Unsloth

Plik: `training/finetune.sh`

```bash
#!/bin/bash
# Wymagania: pip install unsloth transformers datasets trl

python3 - <<'EOF'
from unsloth import FastLanguageModel
from trl import SFTTrainer
from transformers import TrainingArguments
from datasets import load_dataset

# Załaduj model bazowy (np. Qwen2.5-Coder-7B)
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name="unsloth/Qwen2.5-Coder-7B-Instruct-bnb-4bit",
    max_seq_length=4096,
    load_in_4bit=True,
)

model = FastLanguageModel.get_peft_model(
    model,
    r=16,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                    "gate_proj", "up_proj", "down_proj"],
    lora_alpha=16,
    lora_dropout=0,
    bias="none",
    use_gradient_checkpointing="unsloth",
)

dataset = load_dataset("json", data_files="dataset/pcb_samples.jsonl", split="train")

trainer = SFTTrainer(
    model=model,
    tokenizer=tokenizer,
    train_dataset=dataset,
    dataset_text_field="messages",
    max_seq_length=4096,
    args=TrainingArguments(
        per_device_train_batch_size=2,
        gradient_accumulation_steps=4,
        num_train_epochs=3,
        learning_rate=2e-4,
        fp16=True,
        output_dir="./pcb-model-lora",
        logging_steps=10,
    ),
)
trainer.train()

# Eksport do GGUF (do importu w LM Studio)
model.save_pretrained_gguf("pcb-model-gguf", tokenizer, quantization_method="q4_k_m")
print("Model zapisany jako pcb-model-gguf/*.gguf — zaimportuj go do LM Studio")
EOF
```

---

## 6. GUI — podgląd projektu w przeglądarce

Plik: `gui/static/index.html`

```html
<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>PCB Agent Designer</title>
    <!-- KiCanvas — Web Component do podglądu .kicad_pcb -->
    <script type="module" src="https://kicanvas.org/kicanvas/kicanvas.js"></script>
    <style>
        body { font-family: sans-serif; display: flex; height: 100vh; margin: 0; }
        #sidebar { width: 380px; padding: 16px; border-right: 1px solid #ddd; display: flex; flex-direction: column; gap: 12px; }
        #viewer { flex: 1; }
        textarea { width: 100%; height: 120px; resize: vertical; font-size: 14px; }
        button { padding: 10px 16px; background: #2563eb; color: white; border: none; border-radius: 6px; cursor: pointer; }
        button:hover { background: #1d4ed8; }
        #log { font-size: 12px; font-family: monospace; background: #f1f5f9; padding: 10px; border-radius: 4px; height: 200px; overflow-y: auto; white-space: pre-wrap; }
        .export-btns { display: flex; gap: 8px; }
        .export-btns button { background: #16a34a; flex: 1; }
    </style>
</head>
<body>
    <div id="sidebar">
        <h2 style="margin:0">PCB Agent</h2>
        <textarea id="prompt" placeholder="Opisz projekt PCB, np.:&#10;Zaprojektuj wzmacniacz audio na NE5532, zasilanie ±15V, wejście RCA, wyjście na głośnik 8Ω..."></textarea>
        <button onclick="sendPrompt()">▶ Generuj projekt</button>
        <div id="log">Gotowy do pracy...</div>
        <div class="export-btns">
            <button onclick="exportFile('gerber')">⬇ Gerber</button>
            <button onclick="exportFile('kicad')">⬇ KiCad</button>
        </div>
    </div>
    <div id="viewer">
        <kicanvas-embed id="canvas" style="width:100%;height:100%;" theme="dark"></kicanvas-embed>
    </div>

    <script>
        const log = document.getElementById('log');

        function appendLog(msg) {
            log.textContent += '\n' + msg;
            log.scrollTop = log.scrollHeight;
        }

        async function sendPrompt() {
            const prompt = document.getElementById('prompt').value.trim();
            if (!prompt) return;
            appendLog(`> ${prompt}`);

            const res = await fetch('/agent/run', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ prompt })
            });
            const data = await res.json();
            appendLog(data.result);

            // Odśwież podgląd PCB
            const canvas = document.getElementById('canvas');
            canvas.setAttribute('src', '/export/preview?t=' + Date.now());
        }

        async function exportFile(type) {
            const res = await fetch(`/export/${type}`, { method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({})
            });
            const data = await res.json();
            appendLog(`Eksport ${type}: ${JSON.stringify(data)}`);
        }
    </script>
</body>
</html>
```

---

## 7. Rekomendowany model bazowy (bez fine-tuningu)

Na początek (przed fine-tuningiem) użyj gotowego modelu, który dobrze rozumie JSON tool calls:

| Model | Rozmiar | VRAM | Uwagi |
|-------|---------|------|-------|
| `Qwen2.5-Coder-7B-Instruct` | 7B | ~6 GB | **Zalecany** — świetny w structured output |
| `Llama-3.1-8B-Instruct` | 8B | ~6 GB | Dobry ogólny, gorszy w JSON |
| `Mistral-7B-Instruct-v0.3` | 7B | ~5 GB | Solidny, obsługuje function calling |
| `DeepSeek-Coder-V2-Lite` | 16B | ~12 GB | Najlepszy dla kodu, wymaga więcej VRAM |

---

## Plan wdrożenia (kolejność kroków)

```
Faza 1 — Fundament (tydzień 1-2)
├── [ ] Zainstaluj KiCad + sprawdź dostęp do pcbnew Python API
├── [ ] Zbuduj PCBEngine (pcb_engine.py) i przetestuj eksport Gerber
└── [ ] Uruchom FastAPI server, przetestuj endpointy przez Swagger UI

Faza 2 — Agent (tydzień 2-3)
├── [ ] Pobierz Qwen2.5-Coder-7B do LM Studio
├── [ ] Zaimplementuj agent.py z tool calls
└── [ ] Przetestuj ręcznie kilka projektów (filtr RC, dzielnik napięcia, LED+R)

Faza 3 — GUI (tydzień 3-4)
├── [ ] Zintegruj KiCanvas w GUI
├── [ ] Dodaj endpoint /agent/run w FastAPI
└── [ ] Podgląd na żywo podczas generowania

Faza 4 — Fine-tuning (po zebraniu ~100 przykładów)
├── [ ] Zbieraj udane sesje projektowe → dataset JSONL
├── [ ] Fine-tuning z Unsloth (GPU wymagany, min. RTX 3060 12GB)
├── [ ] Eksport do GGUF → import do LM Studio
└── [ ] Porównaj jakość z modelem bazowym

Faza 5 — Rozbudowa
├── [ ] Obsługa schematów (KiCad schemat API)
├── [ ] Automatyczne DRC (Design Rule Check)
├── [ ] Integracja z JLC PCB API (automatyczne zamówienie produkcji)
└── [ ] Baza wiedzy komponentów (wyszukiwarka footprintów)
```

---

## Wymagania systemowe

```
Python >= 3.10
KiCad >= 7.0 (z Python scripting)
LM Studio >= 0.3.x

GPU (opcjonalnie, dla fine-tuningu):
  NVIDIA RTX 3060 12GB lub lepsza
  CUDA 12.x

Python packages:
  fastapi uvicorn pydantic
  openai requests
  pcbnew (dostarczany z KiCad)
  unsloth transformers trl datasets  # tylko do fine-tuningu
```

---

## Przydatne zasoby

- [KiCad Python Scripting](https://docs.kicad.org/8.0/en/scripting/pcbnew.html)
- [KiCanvas Web Component](https://kicanvas.org/)
- [Unsloth Fine-tuning](https://github.com/unslothai/unsloth)
- [LM Studio Docs](https://lmstudio.ai/docs)
- [FreeRouting Autorouter](https://github.com/freerouting/freerouting)
- [OpenAI Tool Calls Format](https://platform.openai.com/docs/guides/function-calling)