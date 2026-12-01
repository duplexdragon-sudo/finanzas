#!/usr/bin/env python3

"""motor_base: lo mínimo del motor de @DuplexDragon_ (fuentes, texto, animaciones, fondo morado/blanco, íconos).

Generado a partir de render.py, render_motion.py, render_tenz_morado.py, render_loud.py, render_dia1u.py y render_sen.py,

SIN cargar fotos, voces ni videos de otros proyectos al importarse. Lo usa _plantilla_noticia.py."""

import os, sys, math, random, subprocess

import numpy as np

from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

FONTS = next((p for p in (os.path.join(HERE, "..", "fonts"), os.path.join(HERE, "..", "fuentes")) if os.path.isdir(p)), os.path.join(HERE, "..", "fonts"))

W, H, FPS = 720, 1280, 30

PUR = (115, 16, 165); LIL = (166, 97, 196); LILL = (228, 205, 238); WHITE = (255, 255, 255); CREAM = (241, 235, 227); INK = (17, 17, 17)

_fc = {}; _bg = {}

def F(name, size):
    k = (name, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(FONTS, name + ".ttf"), size)
    return _fc[k]

SANS = lambda w, s: F(f"poppins-{w}-normal", s)

SERIF = lambda w, s, it=False: F(f"playfair-display-{w}-{'italic' if it else 'normal'}", s)

def text_layer(s, font, fill=WHITE, alpha=255):
    bb = font.getbbox(s); asc, desc = font.getmetrics()
    im = Image.new("RGBA", (bb[2] - bb[0] + 4, asc + desc + 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((2 - bb[0], 2), s, font=font, fill=fill + (alpha,))
    return im

def _safe_comp(dst, src, x, y):
    # alpha_composite que tolera coordenadas fuera del lienzo
    sx0, sy0 = max(0, -x), max(0, -y)
    dx0, dy0 = max(0, x), max(0, y)
    w = min(src.width - sx0, dst.width - dx0); h = min(src.height - sy0, dst.height - dy0)
    if w <= 0 or h <= 0: return
    dst.alpha_composite(src.crop((sx0, sy0, sx0 + w, sy0 + h)), (dx0, dy0))

def paste(dst, src, x, y, alpha=1.0, anchor="mm"):
    if alpha <= 0: return
    if alpha < 1:
        a = src.getchannel("A").point(lambda v: int(v * alpha)); src = src.copy(); src.putalpha(a)
    w, h = src.size
    ox = {"l": 0, "m": w / 2, "r": w}[anchor[0]]; oy = {"t": 0, "m": h / 2, "b": h}[anchor[1]]
    dst.alpha_composite(src, (int(round(x - ox)), int(round(y - oy)))) if 0 else _safe_comp(dst, src, int(round(x - ox)), int(round(y - oy)))

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))

def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)

def eo(x): return 1 - (1 - x) ** 3

def lerp(a, b, x): return a + (b - a) * x

def canvas(color=(0, 0, 0, 0)): return Image.new("RGBA", (W, H), color)

def scale_about(img, s, cx=W / 2, cy=H / 2, bg=(0, 0, 0, 0)):
    if abs(s - 1) < 1e-4: return img
    nw, nh = int(W * s), int(H * s)
    sm = img.resize((nw, nh), Image.BILINEAR)
    out = Image.new("RGBA", (W, H), bg)
    _safe_comp(out, sm, int(cx - cx * s), int(cy - cy * s))
    return out

ANTON = lambda s: F("anton-400-normal", s)

IT = lambda w, s: SERIF(w, s, True)

def clamp01(x): return max(0., min(1., x))

def ease_back(x, s=1.7):
    x = clamp01(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2

def grid(img, col, step=48):
    d = ImageDraw.Draw(img)
    for x in range(0, W, step): d.line((x, 0, x, H), fill=col)
    for y in range(0, H, step): d.line((0, y, W, y), fill=col)

def pop(dst, img, x, y, t, t0, dur=.35, a=1.0, anchor="mm"):
    p = prog(t, t0, t0 + dur)
    if p <= 0: return
    s = max(.01, ease_back(p)); im = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BICUBIC)
    paste(dst, im, x, y, a * clamp01(p * 2.5), anchor)

def shadow(img, dy=18, blur=16, op=.35):
    pad = blur * 3; out = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad + dy), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (40, 0, 60, 255)); sh.putalpha(img.getchannel("A").point(lambda v: int(v * op)))
    tmp = Image.new("RGBA", out.size, (0, 0, 0, 0)); tmp.alpha_composite(sh, (pad, pad + dy))
    out.alpha_composite(tmp.filter(ImageFilter.GaussianBlur(blur))); out.alpha_composite(img, (pad, pad)); return out

def word(dst, s, font, x, y, t, t0, color=INK, anchor="mm", dur=.28):
    p = eo(prog(t, t0, t0 + dur))
    if p <= 0: return
    l = text_layer(s, font, color)
    if p < 1: l = l.filter(ImageFilter.GaussianBlur(4 * (1 - p)))
    paste(dst, l, x, y + 22 * (1 - p), p, anchor)

def burst(r, n=7, col=WHITE):
    im = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0)); d = ImageDraw.Draw(im); rr = random.Random(n)
    for k in range(n):
        a = math.radians(-120 + k * 22 + rr.uniform(-6, 6)); L = r * rr.uniform(.6, 1.0); w = math.radians(rr.uniform(4, 7))
        d.polygon([(r, r), (r + L * math.cos(a - w), r + L * math.sin(a - w)), (r + L * 1.1 * math.cos(a), r + L * 1.1 * math.sin(a)), (r + L * math.cos(a + w), r + L * math.sin(a + w))], fill=col + (255,))
    return im

def _window():
    """Sombra de ventana (luz que entra por una ventana con marco en cruz) para fondos blancos."""
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    for x in (120, 380):
        d.rectangle((x, 0, x + 60, H), fill=255)          # montantes verticales
    d.rectangle((0, 520, W, 570), fill=255)                # travesaño
    for k in range(6): d.line((k * 160 - 200, H, k * 160 + 300, 0), fill=170, width=26)   # hojas/rama diagonal
    m = m.filter(ImageFilter.GaussianBlur(28))
    sh = Image.new("RGBA", (W, H), (60, 40, 80, 0)); sh.putalpha(m.point(lambda v: int(v * .08))); return sh

def bg(kind, ghost=None):
    key = (kind, ghost)
    if key not in _bg:
        if kind == "w": im = canvas(WHITE + (255,)); grid(im, (238, 236, 242, 255)); im.alpha_composite(WINDOW); gc = (226, 222, 232)
        else:
            im = canvas(PUR + (255,)); grid(im, (128, 34, 178, 255), 56); gc = (134, 44, 186)
            b2 = BURST.resize((380, 380)); paste(im, b2.rotate(200, expand=True), W + 170, -170, 1, "rt"); paste(im, b2.rotate(20, expand=True), -170, H + 170, 1, "lb")
        if ghost: paste(im, text_layer(ghost, IT(900, 230), gc), 360, 640)
        _bg[key] = im
    return _bg[key].copy()

def brackets(im, t, col=INK, a=1.0):
    p = eo(clamp01(t * 3)); L = 46; m = lerp(70, 34, p); d = ImageDraw.Draw(im)
    c = col + (int(255 * a * p),)
    for (x, y, sx, sy) in ((m, m + 40, 1, 1), (W - m, m + 40, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)):
        d.line((x, y, x + sx * L, y), fill=c, width=5); d.line((x, y, x, y + sy * L), fill=c, width=5)

def fade_bottom(im, frac=.25):
    a = np.asarray(im.getchannel("A")).astype(np.float32); h = a.shape[0]; y = np.arange(h)[:, None] / h
    a *= np.clip((1 - y) / frac, 0, 1); im = im.copy(); im.putalpha(Image.fromarray(a.astype(np.uint8))); return im

def counter(im, T, t0, t1, v0, v1, font, x, y, col=WHITE, fmt="{:d}"):
    if T < t0: return
    v = int(round(lerp(v0, v1, eo(prog(T, t0, t1))))); paste(im, text_layer(fmt.format(v), font, col), x, y)

def particles(im, T, col=WHITE, a=.6):
    d = ImageDraw.Draw(im)
    for x, y, r, sp in SPARK:
        yy = (y - T * 60 * sp) % H; xx = x + math.sin(T * sp * 2 + x) * 12; aa = int(255 * a * (.4 + .6 * abs(math.sin(T * sp * 3 + y))))
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=col + (aa,))

def rcard(im, r=26, border=PUR):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255); im = im.copy(); im.putalpha(m)
    if border: ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, outline=border + (255,), width=5)
    return shadow(im, 18, 16, .35)

def ring(im, cx, cy, r, T, col=PUR, a=1.0, w=4, dash=18):
    lay = canvas(); d = ImageDraw.Draw(lay); off = T * 40
    for k in range(dash):
        a0 = k * 360 / dash + off; d.arc((cx - r, cy - r, cx + r, cy + r), a0, a0 + 360 / dash * .55, fill=col + (int(255 * a),), width=w)
    im.alpha_composite(lay)

def slam(im, s_, font, x, y, T, t0, col=WHITE, anchor="mm", dur=.22):
    """Texto que cae grande y se asienta (golpe)."""
    p = prog(T, t0, t0 + dur)
    if p <= 0: return
    l = text_layer(s_, font, col); sc = lerp(1.9, 1.0, eo(p)); l = l.resize((max(1, int(l.width * sc)), max(1, int(l.height * sc))), Image.BICUBIC)
    paste(im, l, x, y, clamp01(p * 3), anchor)

def stripes(im, T, t0, col, a=1.0, y=640):
    """Bandas diagonales que barren la pantalla."""
    p = eo(prog(T, t0, t0 + .5))
    if p <= 0: return
    lay = canvas(); d = ImageDraw.Draw(lay)
    for k in range(5):
        x = lerp(-900, 100, p) + k * 170; d.polygon([(x, y + 700), (x + 80, y + 700), (x + 680, y - 700), (x + 600, y - 700)], fill=col + (int(40 * a),))
    im.alpha_composite(lay)

def icon_comment(s=150):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 14, s - 10, s - 40), 34, fill=PUR + (255,)); d.polygon([(40, s - 44), (40, s - 8), (78, s - 44)], fill=PUR + (255,))
    for k in range(3): d.ellipse((42 + k * 26, 58, 58 + k * 26, 74), fill=WHITE + (255,))
    return im

def icon_share(s=150):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(s * .55, 18), (s - 12, s * .45), (s * .55, s * .78), (s * .55, s * .6), (24, s * .62), (40, s * .3), (s * .55, s * .3)], fill=PUR + (255,))
    return im

def namechip(txt, col=PUR, fg=WHITE, size=46):
    f = ANTON(size); tw = int(f.getlength(txt)); c = Image.new("RGBA", (tw + 60, int(size * 1.6))); ImageDraw.Draw(c).rounded_rectangle((0, 0, c.width - 1, c.height - 1), c.height // 2, fill=col + (255,))
    ImageDraw.Draw(c).text((c.width / 2, c.height / 2 + 2), txt, font=f, fill=fg, anchor="mm"); return c

BURST = burst(260)

WINDOW = _window()

SPARK = [(random.Random(k).uniform(0, W), random.Random(k + 99).uniform(0, H), random.Random(k + 7).uniform(2, 5), random.Random(k + 3).uniform(.3, 1)) for k in range(40)]

COMMENT, SHARE = icon_comment(), icon_share()

class _U: pass

U = _U(); U.COMMENT, U.SHARE = COMMENT, SHARE

def impact_fx(img, T, hits):
    """Golpe de cámara en cada corte: zoom, temblor, separación de color y flash corto."""
    for h0 in hits:
        dt = T - h0
        if 0 <= dt < .32:
            amp = 18 * (1 - dt / .32) ** 2; rnd = random.Random(int(T * 1000)); dx, dy = rnd.uniform(-amp, amp), rnd.uniform(-amp, amp)
            big = img.resize((int(W * 1.05), int(H * 1.05)), Image.BILINEAR); ox, oy = (big.width - W) / 2 + dx, (big.height - H) / 2 + dy
            img = big.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
            if dt < .12:
                r, g, b, a = img.split(); sh = int(10 * (1 - dt / .12)) + 2
                r = r.transform(img.size, Image.AFFINE, (1, 0, -sh, 0, 1, 0)); b = b.transform(img.size, Image.AFFINE, (1, 0, sh, 0, 1, 0)); img = Image.merge("RGBA", (r, g, b, a))
            if dt < .05: img = Image.blend(img, canvas(WHITE + (255,)), .45)
            break
    return img
