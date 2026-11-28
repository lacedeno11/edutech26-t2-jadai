"""Servicio local para notas de voz del ensayo. Requiere openai-whisper, small.pt y FFmpeg."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import json
import os
import re
import subprocess
import numpy as np

samples = Path(__file__).resolve().parents[1] / "data" / "ensayo"
def load_transcriber():
    if os.getenv("ASR_ENGINE") == "faster-whisper":
        from faster_whisper import WhisperModel
        def cargar(nombre):
            return WhisperModel(nombre, device="cpu", compute_type="int8",
                                cpu_threads=int(os.getenv("ASR_THREADS", "4")), local_files_only=True)

        modelo = cargar(os.getenv("ASR_MODEL", "tiny"))
        respaldo = os.getenv("ASR_FALLBACK_MODEL")
        modelo_respaldo = cargar(respaldo) if respaldo else None
        vocabulario = re.compile(
            r"\b(hola|buenas|temas?|malla|estudi\w*|aprend\w*|semana|ayud\w*|"
            r"calificacion\w*|notas?|promedio|tareas?|p[aá]ginas?|libros?|asist\w*|"
            r"falt\w*|ausen\w*|conducta|repas\w*|reforz\w*|horario|profesor\w*)\b",
            re.IGNORECASE,
        )

        def interpretar(motor, waveform):
            segments, _ = motor.transcribe(waveform, language="es", beam_size=1, temperature=0,
                                            condition_on_previous_text=False)
            return " ".join(segment.text.strip() for segment in segments).strip()

        def transcribe(waveform):
            pregunta = interpretar(modelo, waveform)
            if modelo_respaldo and not vocabulario.search(pregunta):
                segunda_lectura = interpretar(modelo_respaldo, waveform)
                if vocabulario.search(segunda_lectura):
                    return segunda_lectura
            return pregunta
        return transcribe
    import torch
    import whisper
    torch.set_num_threads(4)
    model = whisper.load_model("small", device="cpu")
    return lambda waveform: model.transcribe(waveform, language="es", fp16=False, temperature=0,
                                            condition_on_previous_text=False)["text"].strip()

transcribe = load_transcriber()

class Audio(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path == "/healthz":
            self.send_response(200)
            self.end_headers()
            return
        files = {f"/muestra/{name}": samples / f"{name}.ogg" for name in ("semana", "ayuda")}
        if self.path not in files or not files[self.path].is_file():
            self.send_error(404)
            return
        data = files[self.path].read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "audio/ogg")
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != "/transcribir":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            size = 0
        if not 0 < size <= 2_000_000:
            self.send_error(413)
            return
        try:
            pcm = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-protocol_whitelist", "pipe",
                                  "-i", "pipe:0", "-t", "30", "-ar", "16000", "-ac", "1",
                                  "-f", "s16le", "pipe:1"], input=self.rfile.read(size),
                                 capture_output=True, timeout=15, check=True).stdout
            if not pcm:
                raise ValueError("audio vacío")
            waveform = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
            text = transcribe(waveform)
        except (subprocess.SubprocessError, ValueError, RuntimeError):
            self.send_error(422, "Audio ilegible")
            return
        result = json.dumps({"pregunta": text}, ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(result)))
        self.end_headers()
        self.wfile.write(result)

if __name__ == "__main__":
    HTTPServer((os.getenv("ASR_LISTEN", "127.0.0.1"), int(os.getenv("ASR_PORT", "5686"))), Audio).serve_forever()
