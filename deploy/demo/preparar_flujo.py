"""Emite el flujo para importar en el servidor. Configurar después números y credenciales en n8n."""
import json
from pathlib import Path

origen = Path(__file__).resolve().parents[2] / "n8n" / "whatsapp-representantes-demo.json"
flujo = json.loads(origen.read_text())
nodo = next(n for n in flujo["nodes"] if n["name"] == "Transcribir audio en español")
assert nodo["parameters"]["url"] == "http://127.0.0.1:5686/transcribir"
nodo["parameters"]["url"] = "http://voz:5686/transcribir"
print(json.dumps(flujo, ensure_ascii=False, indent=2))
