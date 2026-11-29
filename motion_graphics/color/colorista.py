#!/usr/bin/env python3
"""Colorista: revisa la colorimetría de un video o de un cuadro contra una referencia, como un colorista profesional.

Uso:
  python3 colorista.py --ref referencia.jpg --video video.mp4 [--t 1,5,9] [--crop x,y,w,h] [--out informe]
  python3 colorista.py --ref referencia.jpg --img cuadro.jpg

Mide (en cada cuadro y en la referencia):
  - Exposición: percentiles de luma (negro, medios, alto) y % de píxeles recortados (0 y 255).
  - Contraste: rango p5–p95.
  - Saturación media y dominante de color en sombras, medios y altas luces (balance por zona).
  - Tonos de piel: ángulo de tono en el vectorscopio comparado con la "línea de piel" (~123° en el vectorscopio YUV).
Genera:
  - informe.jpg: antes/después, forma de onda (waveform) y vectorscopio de cada cuadro y de la referencia.
  - informe.json + texto en consola con el diagnóstico y las correcciones sugeridas.
"""
import argparse, json, math, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SKIN_LINE = 123.0                                     # ángulo de la línea de tonos de piel en el vectorscopio (grados, convención Cb/Cr)

def load_frames(a):
    if a.img: return [("img", np.asarray(Image.open(a.img).convert("RGB")))]
    ts = [float(x) for x in (a.t or "1,4,8").split(",")]; out = []
    for t in ts:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", a.video, "-frames:v", "1", "-vf", "scale=540:-2", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
        out.append((f"t={t:g}s", np.asarray(Image.open(__import__("io").BytesIO(raw)).convert("RGB"))))
    return out

def ycbcr(a):
    f = a.astype(np.float32)
    y = .299 * f[..., 0] + .587 * f[..., 1] + .114 * f[..., 2]
    cb = -.1687 * f[..., 0] - .3313 * f[..., 1] + .5 * f[..., 2]; cr = .5 * f[..., 0] - .4187 * f[..., 1] - .0813 * f[..., 2]
    return y, cb, cr

def skin_mask(a):
    """Piel aproximada (regla YCbCr clásica)."""
    y, cb, cr = ycbcr(a); return (y > 60) & (cb > -50) & (cb < -5) & (cr > 8) & (cr < 50)

def metrics(a):
    y, cb, cr = ycbcr(a); f = a.astype(np.float32) / 255; l = y / 255
    sat = (f.max(2) - f.min(2)); m = {}
    m["luma_p2_p50_p98"] = [round(float(np.percentile(l, q)), 3) for q in (2, 50, 98)]
    m["recorte_negros_%"] = round(float((a.max(2) <= 3).mean() * 100), 2); m["recorte_blancos_%"] = round(float((a.min(2) >= 252).mean() * 100), 2)
    m["contraste_p5_p95"] = round(float(np.percentile(l, 95) - np.percentile(l, 5)), 3)
    m["saturacion_media"] = round(float(sat.mean()), 3)
    for n, (lo, hi) in (("sombras", (0, .25)), ("medios", (.25, .65)), ("altas", (.65, 1.01))):
        k = (l >= lo) & (l < hi)
        m[f"rgb_{n}"] = [round(float(v), 3) for v in (f[k].mean(0) if k.any() else [0, 0, 0])]
    sk = skin_mask(a)
    if sk.mean() > .005:
        ang = (math.degrees(math.atan2(float(cr[sk].mean()), float(cb[sk].mean()))) + 360) % 360
        m["piel_angulo"] = round(ang, 1); m["piel_desvio_linea"] = round(ang - SKIN_LINE, 1); m["piel_%"] = round(float(sk.mean() * 100), 1)
    return m

def tint(rgb):
    r, g, b = rgb; mx = max(rgb) or 1e-6
    if max(rgb) - min(rgb) < .02: return "neutro"
    if r >= g and r >= b: return "cálido (naranja)" if g > b else "magenta/rojo"
    if b >= r and b >= g: return "frío (azul)" if r < g else "violeta"
    return "verde" if r < b * 1.05 else "amarillo"

def diagnose(m, ref):
    s = []
    p2, p50, p98 = m["luma_p2_p50_p98"]; r2, r50, r98 = ref["luma_p2_p50_p98"]
    if m["recorte_blancos_%"] > 2: s.append(f"Altas luces quemadas ({m['recorte_blancos_%']} %): bajar las altas luces o la exposición.")
    if m["recorte_negros_%"] > 4: s.append(f"Negros aplastados ({m['recorte_negros_%']} %): levantar un poco los negros.")
    if abs(p50 - r50) > .06: s.append(f"Exposición media {'más alta' if p50 > r50 else 'más baja'} que la referencia ({p50:.2f} vs {r50:.2f}): ajustar gamma/medios.")
    if p2 - r2 > .04: s.append("Negros más lavados que la referencia: bajar el punto negro.")
    dc = m["contraste_p5_p95"] - ref["contraste_p5_p95"]
    if abs(dc) > .06: s.append(f"Contraste {'mayor' if dc > 0 else 'menor'} que la referencia ({m['contraste_p5_p95']:.2f} vs {ref['contraste_p5_p95']:.2f}).")
    ds = m["saturacion_media"] - ref["saturacion_media"]
    if abs(ds) > .04: s.append(f"Saturación {'más alta' if ds > 0 else 'más baja'} que la referencia ({m['saturacion_media']:.2f} vs {ref['saturacion_media']:.2f}).")
    for z in ("sombras", "medios", "altas"):
        a_, b_ = tint(m[f"rgb_{z}"]), tint(ref[f"rgb_{z}"])
        if a_ != b_: s.append(f"{z.capitalize()}: el video va {a_}, la referencia va {b_}.")
    if "piel_desvio_linea" in m:
        d = m["piel_angulo"] - ref["piel_angulo"] if "piel_angulo" in ref else m["piel_desvio_linea"]   # se compara con la piel de la referencia
        if abs(d) > 8: s.append(f"Piel desviada respecto a la referencia ({d:+.0f}°): {'demasiado rojiza/magenta' if d > 0 else 'demasiado amarilla/verde'}; corregir con calificador de piel.")
        else: s.append(f"Piel igual que en la referencia ({d:+.0f}°): bien.")
    return s or ["Coincide con la referencia dentro de las tolerancias."]

def scopes(a, w=270, h=200):
    """Forma de onda de luma (izquierda→derecha) + vectorscopio."""
    small = np.asarray(Image.fromarray(a).resize((w, int(a.shape[0] * w / a.shape[1]))))
    y, cb, cr = ycbcr(small); wf = np.zeros((h, w), np.float32)
    for x in range(w):
        col = np.clip((1 - y[:, x] / 255) * (h - 1), 0, h - 1).astype(int); np.add.at(wf[:, x], col, 1)
    wf = Image.fromarray((np.clip(wf / (wf.max() * .25 + 1e-6), 0, 1) * 255).astype(np.uint8)).convert("RGB")
    vs = np.zeros((h, h), np.float32); cx = cy = h / 2
    px = np.clip(cx + cb / 128 * (h / 2), 0, h - 1).astype(int); py = np.clip(cy - cr / 128 * (h / 2), 0, h - 1).astype(int); np.add.at(vs, (py.ravel(), px.ravel()), 1)
    vs = Image.fromarray((np.clip(vs / (vs.max() * .1 + 1e-6), 0, 1) * 255).astype(np.uint8)).convert("RGB"); d = ImageDraw.Draw(vs)
    d.ellipse((2, 2, h - 3, h - 3), outline=(90, 90, 90)); ang = math.radians(SKIN_LINE)
    d.line((cx, cy, cx + math.cos(ang) * h / 2, cy - math.sin(ang) * h / 2), fill=(255, 170, 60), width=2)
    return wf, vs

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--ref", required=True); ap.add_argument("--video"); ap.add_argument("--img"); ap.add_argument("--t")
    ap.add_argument("--crop", help="x,y,w,h de la referencia (por ejemplo, solo la mitad 'después')"); ap.add_argument("--out", default="informe")
    a = ap.parse_args()
    r = Image.open(a.ref).convert("RGB")
    if a.crop: x, y, w, h = map(int, a.crop.split(",")); r = r.crop((x, y, x + w, y + h))
    ref = np.asarray(r); mref = metrics(ref); frames = load_frames(a)
    rows = [("REFERENCIA", ref, mref, [])] + [(n, f, metrics(f), None) for n, f in frames]
    rep = {"referencia": mref, "cuadros": {}}
    print("== REFERENCIA ==", json.dumps(mref, ensure_ascii=False))
    for i, (n, f, m, _) in enumerate(rows[1:], 1):
        dg = diagnose(m, mref); rows[i] = (n, f, m, dg); rep["cuadros"][n] = {"metricas": m, "diagnostico": dg}
        print(f"\n== {n} ==", json.dumps(m, ensure_ascii=False)); [print("  •", x) for x in dg]
    W_, H_ = 270 * 3 + 40, 220 * len(rows) + 10; sheet = Image.new("RGB", (W_, H_), (18, 18, 22)); d = ImageDraw.Draw(sheet)
    for k, (n, f, m, dg) in enumerate(rows):
        y0 = 10 + k * 220; th = Image.fromarray(f); th.thumbnail((270, 200)); sheet.paste(th, (10, y0))
        wf, vs = scopes(f); sheet.paste(wf, (290, y0)); sheet.paste(vs, (570, y0)); d.text((12, y0 + 2), n, fill=(255, 230, 0))
    sheet.save(a.out + ".jpg", quality=90); json.dump(rep, open(a.out + ".json", "w"), ensure_ascii=False, indent=1)
    print(f"\nInforme: {a.out}.jpg y {a.out}.json")

if __name__ == "__main__":
    main()
