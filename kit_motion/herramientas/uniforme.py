#!/usr/bin/env python3
"""Color uniforme en todo el video:
1) calcula el shot match (igualar.py) usando cuadros de TODO el video (cada 0,5 s);
2) mide cada cuadro ya corregido (luma media y balance R/G/B) y calcula una ganancia por cuadro
   para llevarlo al promedio del video, suavizada en el tiempo (ventana ~1,5 s) para que no parpadee.
Uso: uniforme.py --video v.mp4 --ref ref.jpg [--crop x,y,w,h] --out color.json [--fuerza .8] [--hasta 29.4]
Salida: color.json con {"match": params, "fps_muestras": 2, "ganancias": [[r,g,b], ...]} y un informe de uniformidad."""
import argparse, json, subprocess, sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import igualar as I
LW = np.array([.299, .587, .114], np.float32)
def muestras(video, hasta, fps=2, w=270):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-t", str(hasta), "-i", video, "-vf", f"fps={fps},scale={w}:-2", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    h = int(round(w * 16 / 9 / 2) * 2); return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
def stats(a):
    f = a.astype(np.float32) / 255; l = f @ LW; k = (l > .08) & (l < .92)       # sin negros ni blancos recortados
    return float(l.mean()), (f[k].mean(0) if k.any() else f.reshape(-1, 3).mean(0))
def suavizar(x, n=3):
    k = np.ones(2 * n + 1) / (2 * n + 1); xp = np.pad(x, ((n, n), (0, 0)), mode="edge"); return np.stack([np.convolve(xp[:, i], k, "valid") for i in range(x.shape[1])], 1)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--video"); ap.add_argument("--ref"); ap.add_argument("--crop"); ap.add_argument("--out"); ap.add_argument("--fuerza", type=float, default=.8); ap.add_argument("--hasta", type=float, default=600)
    a = ap.parse_args(); fr = muestras(a.video, a.hasta)
    r = Image.open(a.ref).convert("RGB")
    if a.crop: x, y, w, h = map(int, a.crop.split(",")); r = r.crop((x, y, x + w, y + h))
    p = I.calcular(np.asarray(r), list(fr[::2]), a.fuerza)
    g = [I.aplicar(f, p) for f in fr]; st = [stats(x) for x in g]
    L = np.array([s[0] for s in st]); C = np.array([s[1] for s in st]); tgtL = float(np.median(L)); tgtC = np.median(C / C.mean(1, keepdims=True), 0)
    gl = np.clip(tgtL / np.maximum(L, 1e-3), .8, 1.25)[:, None]; gc = np.clip(tgtC / (C / C.mean(1, keepdims=True)), .9, 1.1)
    gan = suavizar(gl * gc, 3)
    g2 = [np.clip(x.astype(np.float32) * k, 0, 255).astype(np.uint8) for x, k in zip(g, gan)]; st2 = [stats(x) for x in g2]
    L2 = np.array([s[0] for s in st2]); C2 = np.array([s[1] for s in st2])
    print(f"Cuadros revisados: {len(fr)} (cada 0,5 s)")
    print(f"Variación de brillo entre cuadros  antes: ±{L.std():.3f}   después: ±{L2.std():.3f}")
    print(f"Variación de color (R/B) entre cuadros  antes: ±{(C[:, 0] / C[:, 2]).std():.3f}   después: ±{(C2[:, 0] / C2[:, 2]).std():.3f}")
    json.dump({"match": p, "fps_muestras": 2, "ganancias": gan.tolist()}, open(a.out, "w"))
    s = Image.new("RGB", (135 * 12, 240 * ((len(g2) + 11) // 12)))
    for i, x in enumerate(g2): s.paste(Image.fromarray(x).resize((135, 240)), ((i % 12) * 135, (i // 12) * 240))
    s.save(a.out.replace(".json", "_hoja.jpg"), quality=85); print("hoja:", a.out.replace(".json", "_hoja.jpg"))
