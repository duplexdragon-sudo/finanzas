#!/usr/bin/env python3
"""Genera la voz (ElevenLabs, voz Andrés, eleven_v4) de cada frase de <proyecto>/guion.json con tiempos por letra.
Uso: python3 gen_voz.py <carpeta_proyecto>
Necesita acceso a api.elevenlabs.io con la clave configurada en el entorno (nunca en el repositorio).
Salida: <proyecto>/voz/lNN.wav (acelerada 1,1×) y lNN.json (tiempos divididos entre 1,1). Solo regenera las frases que cambiaron."""
import json, os, base64, subprocess, sys, urllib.request
D = os.path.abspath(sys.argv[1]); L = json.load(open(f"{D}/guion.json")); os.makedirs(f"{D}/voz", exist_ok=True)
KEY = os.environ.get("ELEVENLABS_API_KEY", "x")       # en Claude Code en la nube el proxy pone la clave real
for i, line in enumerate(L):
    js = f"{D}/voz/l{i:02d}.json"
    if os.path.exists(js) and json.load(open(js)).get("_text") == line: continue
    req = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/OKVzBuEkwwiTZZFB3pCw/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps({"text": line, "model_id": "eleven_v4"}).encode(), headers={"Content-Type": "application/json", "xi-api-key": KEY})
    r = json.load(urllib.request.urlopen(req, timeout=120))
    open(f"{D}/voz/l{i:02d}.mp3", "wb").write(base64.b64decode(r["audio_base64"]))
    al = r["alignment"]; al["character_start_times_seconds"] = [t / 1.1 for t in al["character_start_times_seconds"]]
    al["character_end_times_seconds"] = [t / 1.1 for t in al["character_end_times_seconds"]]; al["_text"] = line
    json.dump(al, open(js, "w"))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{D}/voz/l{i:02d}.mp3", "-af", "atempo=1.1", "-ar", "48000", "-ac", "2", f"{D}/voz/l{i:02d}.wav"], check=True)
    print(i, "ok", flush=True)
