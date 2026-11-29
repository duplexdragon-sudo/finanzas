#!/usr/bin/env python3
"""Shot match: calcula una corrección fija (curva de luma + balance por zonas + saturación) para que un video
se parezca a una referencia. Uso: igualar.py --ref ref.jpg [--crop x,y,w,h] --frames a.png,b.png,... --out params.json [--fuerza 0.85]"""
import argparse, json, numpy as np
from PIL import Image
LW = np.array([.299, .587, .114], np.float32); ZON = ((0, .25), (.25, .65), (.65, 1.01))
def zonas(f, l):
    return [f[(l >= a) & (l < b)].mean(0) if ((l >= a) & (l < b)).any() else np.array([.5, .5, .5]) for a, b in ZON]
def calcular(ref, frames, fuerza=.85):
    r = ref.astype(np.float32) / 255; lr = r @ LW
    v = np.concatenate([x.reshape(-1, 3) for x in frames]).astype(np.float32) / 255; lv = v @ LW
    qs = np.linspace(0, 100, 21); src = np.percentile(lv, qs); dst = np.percentile(lr, qs)
    dst = src + (dst - src) * fuerza; src = np.maximum.accumulate(src + np.arange(21) * 1e-5)
    lv2 = np.interp(lv, src, dst); v2 = v * (lv2 / np.maximum(lv, 1e-4))[:, None]
    zr, zv = zonas(r, lr), zonas(np.clip(v2, 0, 1), lv2)
    gan = [list(map(float, 1 + ((a / np.maximum(b, 1e-3)) / ((a / np.maximum(b, 1e-3)) @ LW) * (b @ LW / max(float(a @ LW), 1e-3)) - 1) * fuerza)) for a, b in zip(zr, zv)]
    gan = [[float(np.clip(x, .72, 1.35)) for x in g] for g in gan]                        # límites: nunca corregir de más
    vz = np.clip(v2 * np.array(gan[1], np.float32), 0, 1)
    sr = float((r.max(1) - r.min(1)).mean()); sv = float((vz.max(1) - vz.min(1)).mean())
    return {"curva_src": src.tolist(), "curva_dst": dst.tolist(), "ganancias_zonas": gan, "saturacion": float(np.clip(1 + (sr / max(sv, 1e-3) - 1) * fuerza, .8, 1.4))}
def aplicar(a, p):
    f = a.astype(np.float32) / 255; l = f @ LW
    l2 = np.interp(l, p["curva_src"], p["curva_dst"]); f = f * (l2 / np.maximum(l, 1e-4))[..., None]
    w = [np.clip(1 - l2 / .35, 0, 1), np.clip(1 - np.abs(l2 - .45) / .3, 0, 1), np.clip((l2 - .55) / .45, 0, 1)]
    tot = sum(w) + 1e-4; g = sum(wi[..., None] * np.array(gi, np.float32) for wi, gi in zip(w, p["ganancias_zonas"])) / tot[..., None]
    f = np.clip(f * g, 0, 1); ll = (f @ LW)[..., None]; f = np.clip(ll + (f - ll) * p["saturacion"], 0, 1)
    return (f * 255).astype(np.uint8)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--ref"); ap.add_argument("--crop"); ap.add_argument("--frames"); ap.add_argument("--out"); ap.add_argument("--fuerza", type=float, default=.85)
    a = ap.parse_args(); r = Image.open(a.ref).convert("RGB")
    if a.crop: x, y, w, h = map(int, a.crop.split(",")); r = r.crop((x, y, x + w, y + h))
    p = calcular(np.asarray(r), [np.asarray(Image.open(f).convert("RGB")) for f in a.frames.split(",")], a.fuerza)
    json.dump(p, open(a.out, "w"), indent=1); print(json.dumps({k: v for k, v in p.items() if not k.startswith("curva")}, indent=1))

def vivo(a, vib=.55, contraste=1.06, led=.35):
    """Look gamer: vibrance (sube más los colores apagados), un poco más de contraste
    y devuelve parte del morado/azul de los LED en las sombras. Cuida la piel (tonos naranjas suben menos)."""
    f = a.astype(np.float32) / 255; l = (f @ LW)[..., None]
    sat = f.max(2, keepdims=True) - f.min(2, keepdims=True)
    piel = ((f[..., 0:1] > f[..., 1:2]) & (f[..., 1:2] > f[..., 2:3])).astype(np.float32) * .5      # naranjas: la mitad del efecto
    f = np.clip(l + (f - l) * (1 + vib * (1 - sat) * (1 - piel)), 0, 1)
    f = np.clip(.5 + (f - .5) * contraste, 0, 1)
    b = np.clip((f[..., 2:3] - f[..., 0:1]) * 3, 0, 1) * np.clip(1 - l / .5, 0, 1)
    f = np.clip(f + b * led * np.array([.10, -.02, .22], np.float32), 0, 1)                         # morado LED en sombras
    return (f * 255).astype(np.uint8)

def piel(a, orig, fuerza=.7, objetivo=(1.0, .73, .54)):
    """Calificador de piel: detecta la piel en el cuadro ORIGINAL (antes del color) y en el cuadro corregido
    la lleva a la proporción R:G:B de una piel natural (la de la referencia ≈ 1 : 0,76 : 0,61), manteniendo su brillo.
    Así el look puede ser muy saturado y la piel no queda roja ni naranja."""
    o = orig.astype(np.float32); y = .299 * o[..., 0] + .587 * o[..., 1] + .114 * o[..., 2]
    cb = -.1687 * o[..., 0] - .3313 * o[..., 1] + .5 * o[..., 2]; cr = .5 * o[..., 0] - .4187 * o[..., 1] - .0813 * o[..., 2]
    sat = (o.max(2) - o.min(2)) / np.maximum(o.max(2), 1)
    m = (np.clip((cr - 5) / 5, 0, 1) * np.clip((32 - cr) / 6, 0, 1) * np.clip((-cb - 3) / 5, 0, 1) * np.clip((cb + 34) / 6, 0, 1)
         * np.clip((y - 45) / 30, 0, 1) * np.clip((sat - .07) / .06, 0, 1) * np.clip((.55 - sat) / .1, 0, 1))      # solo tonos piel (no blancos ni grises)
    from PIL import Image, ImageFilter
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))).astype(np.float32)[..., None] / 255 * fuerza
    f = a.astype(np.float32); lum = (f @ np.array([.299, .587, .114], np.float32))[..., None]
    t = np.array(objetivo, np.float32); t = t / (t @ np.array([.299, .587, .114], np.float32))
    tgt = lum * t
    return np.clip(f * (1 - m) + tgt * m, 0, 255).astype(np.uint8)

def blancos(a, orig, fuerza=.8):
    """Protege los blancos: lo que en el original era blanco o gris claro (caja de consola, papel) vuelve a ser neutro."""
    o = orig.astype(np.float32); y = o @ LW * 1.0; sat = (o.max(2) - o.min(2)) / np.maximum(o.max(2), 1)
    m = (np.clip((y - 150) / 40, 0, 1) * np.clip((.16 - sat) / .08, 0, 1))
    from PIL import Image, ImageFilter
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)[..., None] / 255 * fuerza
    f = a.astype(np.float32); l = (f @ LW)[..., None]
    return np.clip(f * (1 - m) + np.repeat(l, 3, 2) * m, 0, 255).astype(np.uint8)

def piel_original(a, orig, fuerza=.9, sat_piel=1.08):
    """La piel conserva el COLOR del original (solo toma el brillo del cuadro corregido).
    Así el look puede ser muy vivo sin que la piel se vea gris, roja ni naranja."""
    o = orig.astype(np.float32); y = o @ LW
    cb = -.1687 * o[..., 0] - .3313 * o[..., 1] + .5 * o[..., 2]; cr = .5 * o[..., 0] - .4187 * o[..., 1] - .0813 * o[..., 2]
    sat = (o.max(2) - o.min(2)) / np.maximum(o.max(2), 1)
    m = (np.clip((cr - 4) / 5, 0, 1) * np.clip((34 - cr) / 6, 0, 1) * np.clip((-cb - 2) / 5, 0, 1) * np.clip((cb + 36) / 6, 0, 1)
         * np.clip((y - 40) / 30, 0, 1) * np.clip((sat - .06) / .06, 0, 1) * np.clip((.6 - sat) / .1, 0, 1))
    from PIL import Image, ImageFilter
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))).astype(np.float32)[..., None] / 255 * fuerza
    f = a.astype(np.float32); lf = (f @ LW)[..., None]; lo = y[..., None]
    t = lf + (o - lo) * sat_piel * (lf / np.maximum(lo, 1))                        # color del original, brillo del corregido
    return np.clip(f * (1 - m) + t * m, 0, 255).astype(np.uint8)
