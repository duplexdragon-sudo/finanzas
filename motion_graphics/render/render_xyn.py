#!/usr/bin/env python3
"""Xynapse (XE) en Rise of Queen, parte 1: el torneo, el formato, el Grupo D y el calendario.
Datos: gráficos oficiales de Rise of Queen (sorteo 28-nov, grupos y calendario del Grupo D), GamerPlug/Challengermode
(EEC Entertainment, primer torneo femenino para Colombia y LatAm, grupos + eliminación directa, placa + 6 audífonos)."""
import os, sys, math, wave, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import render_fc_skills as F
import render_smg as S
from render_smg import (W, H, PUR, LIL, LILL, WHITE, INK, ANTON, IT, SANS, bg, shadow, clamp01, text_layer, paste, prog, eo, lerp, canvas,
                        scale_about, word, pop, ease_back, slam, ring, stripes, particles, brackets, U, counter)
HERE = os.path.dirname(os.path.abspath(__file__)); PD = os.path.join(HERE, "..", "xyn"); FPS = 30
SONG = os.path.join(HERE, "..", "audio", "musica", "c9_ext84.wav")
GOLD = (214, 166, 62)

N = len(json.load(open(os.path.join(PD, "guion.json")))); DL, WT = [], []
for i in range(N):
    w = wave.open(os.path.join(PD, "voz", f"l{i:02d}.wav")); DL.append(w.getnframes() / w.getframerate())
    al = json.load(open(os.path.join(PD, "voz", f"l{i:02d}.json"))); ws, cur, st = [], "", None
    for ch, a in zip(al["characters"], al["character_start_times_seconds"]):
        if ch.isspace():
            if cur: ws.append((cur, st)); cur = ""
        else:
            if not cur: st = a
            cur += ch
    if cur: ws.append((cur, st))
    WT.append(ws)
LS = []; t = .15
for d in DL: LS.append(t); t += d + .2
DUR = t + 1.0
SEG = {f"L{i}": (LS[i] - .1 if i else 0.0) for i in range(N)}
ORDER = sorted(SEG, key=SEG.get)
def wx(k, w_, n=0):
    hits = [st for w, st in WT[k] if w.strip(".,:;¿?¡!…").lower() == w_.lower()]
    if not hits: raise KeyError((k, w_))
    return LS[k] + hits[min(n, len(hits) - 1)]

# ---------- logos (blanco/morado según el fondo) ----------
LG = os.path.join(PD, "logos")
def _mask(n):
    if n == "D2":                                         # Xynapse: el logo XE en alta
        a = np.asarray(Image.open("/home/user/finanzas/motion_graphics/marcas/marca_xe.png").convert("RGBA").getchannel("A")).astype(float)
        m = Image.fromarray(a.astype(np.uint8)).resize((120, 120), Image.LANCZOS); c = Image.new("L", (164, 164)); c.paste(m, (22, 22)); return c
    im = np.asarray(Image.open(os.path.join(LG, f"{n}_mono.png")).convert("RGBA")).astype(float)
    sym = np.clip((255 - im[..., 1]) / 200, 0, 1) * (im[..., 3] / 255); return Image.fromarray((sym * 255).astype(np.uint8))
MASK = {f"{g}{k}": _mask(f"{g}{k}") for g in "ABCDE" for k in range(1, 5)}
_LC = {}
def logo(n, sz, purple_bg, glow=False):
    sz = max(4, int(sz)); key = (n, sz, purple_bg, glow)
    if key not in _LC:
        disc, sym = (WHITE, PUR) if purple_bg else (PUR, WHITE)
        c = Image.new("RGBA", (164, 164)); ImageDraw.Draw(c).ellipse((0, 0, 163, 163), fill=disc + (255,))
        s = Image.new("RGBA", (164, 164), sym + (255,)); s.putalpha(MASK[n]); c.alpha_composite(s)
        if glow: ImageDraw.Draw(c).ellipse((9, 9, 154, 154), outline=sym + (255,), width=7)
        _LC[key] = shadow(c.resize((sz, sz), Image.LANCZOS), 6, 6, .3)
    return _LC[key]
ALL = [f"{g}{k}" for g in "ABCDE" for k in range(1, 5)]
NAMES_D = {"D1": "FEARLESS", "D2": "XYNAPSE", "D3": "PANELA+57", "D4": "SPIKE GIRLS"}

# ---------- piezas ----------
def crown(sz, col):
    c = Image.new("RGBA", (sz, int(sz * .75))); d = ImageDraw.Draw(c); w, h = c.size; f = col + (255,)
    d.polygon([(w * .06, h * .3), (w * .3, h * .55), (w * .5, h * .08), (w * .7, h * .55), (w * .94, h * .3), (w * .84, h * .8), (w * .16, h * .8)], fill=f)
    d.rounded_rectangle((w * .14, h * .84, w * .86, h * .98), int(h * .05), fill=f)
    for x, y in ((.06, .3), (.5, .08), (.94, .3)): d.ellipse((w * x - h * .07, h * y - h * .07, w * x + h * .07, h * y + h * .07), fill=f)
    return c
def headphones(sz, col):
    c = Image.new("RGBA", (sz, sz)); d = ImageDraw.Draw(c); f = col + (255,); wd = max(6, sz // 11)
    d.arc((sz * .12, sz * .08, sz * .88, sz * .84), 180, 360, fill=f, width=wd)
    for x in (.08, .7): d.rounded_rectangle((sz * x, sz * .45, sz * (x + .22), sz * .88), int(sz * .07), fill=f)
    return c
def plaque(sz, col, col2):
    c = Image.new("RGBA", (sz, int(sz * 1.2))); d = ImageDraw.Draw(c); w, h = c.size
    d.rounded_rectangle((0, 0, w - 1, h - 1), int(w * .1), fill=col + (255,)); d.rounded_rectangle((w * .1, h * .08, w * .9, h * .92), int(w * .07), outline=col2 + (255,), width=max(4, w // 30))
    cr = crown(int(w * .5), col2); c.alpha_composite(cr, ((w - cr.width) // 2, int(h * .22)))
    for k in range(3): d.rounded_rectangle((w * .25, h * (.62 + k * .09), w * .75, h * (.62 + k * .09) + h * .035), 4, fill=col2 + (255,))
    return shadow(c, 10, 10, .3)
def pur(T, name):
    im = Image.new("RGBA", (W, H), PUR + (255,)); stripes(im, T, SEG[name], WHITE); ring(im, 360, 640, 330, T * 1.5, LILL, .35); ring(im, 360, 640, 280, -T * 1.6, WHITE, .3, 3, 24); return im
def white(T): im = bg("w"); ring(im, 360, 640, 300, T * 1.4, PUR, .25, 3, 22); return im
def flash(im, T, ts):
    tt = T - max([x for x in ts if x <= T] or [-9])
    return Image.blend(im, canvas(LILL + (255,)), .75 * (1 - tt / .12)) if 0 < tt < .12 and T > .3 else im
def fit(txt, size, maxw=580):
    f = ANTON(size)
    while f.getlength(txt) > maxw and size > 20: size -= 2; f = ANTON(size)
    return f
def chip(txt, col, fg, size=28): return F.chip(txt, col, fg, size)
def head(im, T, t0, chip_txt, title, fg, pb):
    pop(im, chip(chip_txt, WHITE if pb else PUR, PUR if pb else WHITE, 30), 360, 205, T, t0 + .05, .3); slam(im, title, fit(title, 84), 360, 275, T, t0 + .1, fg)
def note(im, T, t0, txt, pb, y):
    pop(im, chip(txt, WHITE if pb else PUR, PUR if pb else WHITE, 30), 360, y, T, t0 - .05, .3)
def ringlogos(im, T, cx, cy, r, sz, pb, a=1.0, t0=0.0, xe_front=True):
    """Anillo con los 20 logos; Xynapse más grande, con borde dorado y siempre delante."""
    items = []
    for j, n in enumerate(ALL):
        ang = T * .5 + j * 2 * math.pi / len(ALL); x, y = cx + r * math.cos(ang), cy + r * .95 * math.sin(ang)
        p = ease_back(prog(T, t0 + j * .03, t0 + j * .03 + .3), 1.5)
        if p <= 0: continue
        big = n == "D2"; l = logo(n, int(sz * (1.55 if big else 1) * p), pb, glow=big)
        items.append((2 if big else (math.sin(ang) + 1) / 2, l, x, y))
    for _, l, x, y in sorted(items, key=lambda z: z[0]): paste(im, l, x, y, a)

def calcard(top, mes, dia, w=290, h=320):
    c = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=WHITE + (255,), outline=PUR + (255,), width=5)
    d.rounded_rectangle((0, 0, w - 1, 90), 28, fill=PUR + (255,)); d.rectangle((0, 60, w - 1, 90), fill=PUR + (255,))
    d.text((w / 2, 48), top, font=ANTON(44), fill=WHITE, anchor="mm")
    for x in (80, w - 80): d.rounded_rectangle((x - 10, -20, x + 10, 26), 8, fill=(60, 10, 90, 255))
    d.text((w / 2, 180), dia, font=ANTON(130), fill=PUR, anchor="mm"); d.text((w / 2, 280), mes, font=ANTON(48), fill=INK, anchor="mm")
    return shadow(c, 14, 12, .35)
def calflip(im, T, t0, t1, cards, x=360, y=560):
    if T < t0: return
    a = eo(clamp01((T - t0) / .3)); f = eo(clamp01((T - t0) / max(.1, t1 - t0))) * (len(cards) - 1); i = int(f); fr = f - i
    if T >= t1: i, fr = len(cards) - 1, 0
    card_ = cards[i]
    if fr > 0 and i < len(cards) - 1:
        sy = abs(math.cos(math.pi * fr)); card_ = cards[i] if fr < .5 else cards[i + 1]; card_ = card_.resize((card_.width, max(1, int(card_.height * sy))), Image.BICUBIC)
    b = 1 + .12 * math.exp(-(T - t1) * 7) if T >= t1 else 1
    if b != 1: card_ = card_.resize((int(card_.width * b), int(card_.height * b)), Image.BICUBIC)
    paste(im, card_, x, y, a)
CAL_D3 = [calcard("JUEVES", "DIC", "1"), calcard("JUEVES", "DIC", "2"), calcard("JUEVES", "DIC", "3")]
CAL_11 = calcard("VIERNES", "DIC", "11"); CAL_17 = calcard("JUEVES", "DIC", "17")
def versus(im, T, t0, opp, x, y, pb, sz=110):
    p = ease_back(prog(T, t0, t0 + .35), 1.5)
    if p <= 0: return
    paste(im, logo("D2", int(sz * p), pb, glow=True), x - sz * .9, y, clamp01(p * 2)); paste(im, logo(opp, int(sz * p), pb), x + sz * .9, y, clamp01(p * 2))
    paste(im, text_layer("VS", ANTON(int(46 * max(.1, p))), WHITE if pb else PUR), x, y, clamp01(p * 2))
POSTER = Image.open(os.path.join(PD, "roster.png")).convert("RGBA").crop((0, 50, 498, 835))   # sin la interfaz de Instagram

PURPLE_SC = {"L0", "L2", "L4", "L6", "L8"}
def scene(name, T):
    t0 = SEG[name]
    if name == "L0":                                   # gancho: el equipo primero
        tb, tc = wx(0, "Ráis") - .05, wx(0, "femenino") - .05
        if T < tb:
            im = pur(T, name); slam(im, "XYNAPSE", ANTON(130), 360, 250, T, .05, WHITE)
            ringlogos(im, T, 360, 640, 255, 62, True, .9, .1); pop(im, logo("D2", 230, True, glow=True), 360, 640, T, .05, .35)
        elif T < tc:
            im = white(T); slam(im, "RISE OF QUEEN", fit("RISE OF QUEEN", 96), 360, 270, T, tb, PUR)
            pop(im, crown(300, PUR), 360, 610, T, tb + .05, .35); pop(im, logo("D2", 120, False, glow=True), 360, 860, T, tb + .25, .3)
        else:
            im = pur(T, name); slam(im, "TORNEO FEMENINO", fit("TORNEO FEMENINO", 90), 360, 270, T, tc, WHITE)
            pop(im, chip("VALORANT", WHITE, PUR, 44), 360, 380, T, tc + .2, .3)
            pc = ease_back(prog(T, tc + .1, tc + .45), 1.2)
            if pc > 0:
                pst = POSTER.resize((int(330 * lerp(.8, 1, pc)), int(330 * POSTER.height / POSTER.width * lerp(.8, 1, pc))), Image.LANCZOS)
                fr = Image.new("RGBA", (pst.width + 12, pst.height + 12), WHITE + (255,)); fr.alpha_composite(pst, (6, 6)); paste(im, shadow(fr, 10, 10, .35), 360, 735, clamp01(pc * 2))
        return flash(im, T, (tb, tc))
    pb = name in PURPLE_SC; fg = WHITE if pb else PUR; im = pur(T, name) if pb else white(T)
    if name == "L1":
        head(im, T, t0, "EL TORNEO", "RISE OF QUEEN", fg, pb); pop(im, crown(230, PUR), 360, 520, T, t0 + .2, .35)
        note(im, T, wx(1, "organiza"), "ORGANIZA EEC ENTERTAINMENT", pb, 740)
        note(im, T, wx(1, "primer"), "SU PRIMER TORNEO FEMENINO", pb, 810)
        note(im, T, wx(1, "Colombia"), "COLOMBIA Y LATINOAMÉRICA", pb, 880)
    elif name == "L2":
        tv = wx(2, "veinte"); tcor = wx(2, "corona") - .1
        counter(im, T, tv - .1, tv + .6, 0, 20, ANTON(110), 360, 250, WHITE)
        ringlogos(im, T, 360, 650, 270, 66, True, 1, t0 + .1)
        pop(im, crown(220, WHITE), 360, 640, T, tcor, .35)
        note(im, T, wx(2, "una"), "UNA SOLA CORONA", pb, 1010)
    elif name == "L3":
        head(im, T, t0, "FORMATO", "ASÍ SE JUEGA", fg, pb)
        tf = wx(3, "fase")
        p = ease_back(prog(T, tf - .1, tf + .25), 1.3)
        if p > 0:                                      # cuadrícula de 5 grupos de 4
            bx = Image.new("RGBA", (560, 250)); d = ImageDraw.Draw(bx); d.rounded_rectangle((0, 0, 559, 249), 26, fill=PUR + (255,))
            d.text((280, 34), "FASE DE GRUPOS", font=ANTON(40), fill=WHITE, anchor="mm")
            for gi, g in enumerate("ABCDE"):
                x = 70 + gi * 105; d.text((x, 82), g, font=ANTON(36), fill=WHITE if g == "D" else (190, 150, 220), anchor="mm")
                for k in range(4):
                    on = T >= wx(3, "cinco") - .05 + gi * .06
                    c = (WHITE if g == "D" else (190, 150, 220)) if on else (150, 90, 190)
                    d.ellipse((x - 14, 108 + k * 34, x + 14, 136 + k * 34), fill=c + (255,))
            paste(im, shadow(bx.resize((max(1, int(560 * p)), max(1, int(250 * p)))), 10, 10, .3), 360, 520, clamp01(p * 2))
        note(im, T, wx(3, "cinco"), "5 GRUPOS DE 4 EQUIPOS", pb, 700)
        note(im, T, wx(3, "todos"), "TODOS CONTRA TODOS", pb, 765)
        te = wx(3, "Después") - .05; q = ease_back(prog(T, te, te + .35), 1.3)
        if q > 0:
            bx = Image.new("RGBA", (560, 150)); d = ImageDraw.Draw(bx); d.rounded_rectangle((0, 0, 559, 149), 26, fill=INK + (255,))
            d.text((280, 42), "ELIMINACIÓN DIRECTA", font=ANTON(42), fill=WHITE, anchor="mm")
            for k in range(4): y = 82 + k * 14; d.line((150, y, 230, y), fill=WHITE + (255,), width=4)
            d.line((230, 82, 230, 96), fill=WHITE + (255,), width=4); d.line((230, 110, 230, 124), fill=WHITE + (255,), width=4)
            d.line((230, 89, 300, 89), fill=WHITE + (255,), width=4); d.line((230, 117, 300, 117), fill=WHITE + (255,), width=4)
            d.line((300, 89, 300, 117), fill=WHITE + (255,), width=4); d.line((300, 103, 380, 103), fill=WHITE + (255,), width=4)
            cr = crown(56, WHITE); bx.alpha_composite(cr, (392, 82))
            paste(im, shadow(bx.resize((max(1, int(560 * q)), max(1, int(150 * q)))), 10, 10, .3), 360, 900, clamp01(q * 2))
    elif name == "L4":
        tg, tj = wx(4, "Grupo") - .05, wx(4, "junto") - .05
        head(im, T, t0, "SORTEO", "GRUPO D", fg, pb)
        if T < tj:                                     # la tabla completa, con énfasis en el D
            hp = eo(prog(T, tg, tg + .3))
            for gi, g in enumerate("ABCDE"):
                y = 400 + gi * 112; isD = g == "D"; a = 1 if (isD or hp == 0) else lerp(1, .3, hp); sc = 1 + (.12 * hp if isD else 0)
                p = ease_back(prog(T, t0 + .1 + gi * .08, t0 + .4 + gi * .08), 1.4)
                if p <= 0: continue
                if isD and hp > 0:
                    bar = Image.new("RGBA", (600, 104)); ImageDraw.Draw(bar).rounded_rectangle((0, 0, 599, 103), 30, fill=(255, 255, 255, 60), outline=WHITE + (255,), width=4); paste(im, bar, 360, y, hp)
                paste(im, text_layer(g, ANTON(int(54 * sc)), WHITE), 105, y, a * clamp01(p * 2))
                for k in range(4):
                    n = f"{g}{k + 1}"; paste(im, logo(n, int(78 * sc * p * (1.15 if n == "D2" else 1)), True, glow=n == "D2"), 210 + k * 120, y, a * clamp01(p * 2))
        else:                                          # el Grupo D en grande, con nombres
            for k, n in enumerate(("D1", "D2", "D3", "D4")):
                x, y = (215 if k % 2 == 0 else 505), (500 if k < 2 else 810); big = n == "D2"
                tt = tj + {"D1": wx(4, "Fírles") - tj, "D2": 0, "D3": wx(4, "Panela") - tj, "D4": wx(4, "Spáik") - tj}[n] - .05
                p = ease_back(prog(T, tt, tt + .35), 1.5)
                if p <= 0: continue
                paste(im, logo(n, int((190 if big else 160) * p), True, glow=big), x, y, clamp01(p * 2))
                paste(im, chip(NAMES_D[n], WHITE, PUR, 32 if big else 24), x, y + 135, clamp01(p * 2))
        return flash(im, T, (tj,))
    elif name == "L5":
        head(im, T, t0, "EL PREMIO", "LA CORONA", fg, pb)
        pop(im, plaque(200, PUR, WHITE), 230, 560, T, wx(5, "placa") - .1, .35); pop(im, headphones(200, PUR), 500, 560, T, wx(5, "audífonos") - .15, .35)
        note(im, T, wx(5, "placa"), "PLACA PARA LAS CAMPEONAS", pb, 800)
        note(im, T, wx(5, "audífonos"), "6 AUDÍFONOS PARA EL ROSTER", pb, 870)
    elif name == "L6":
        head(im, T, t0, "EL DEBUT", "XYNAPSE VS PANELA+57", fg, pb)
        calflip(im, T, wx(6, "jueves") - .1, wx(6, "tres"), CAL_D3, 360, 530)
        versus(im, T, wx(6, "Panela") - .1, "D3", 360, 820, pb)
        note(im, T, wx(6, "nueve"), "9:30 P. M.", pb, 960); note(im, T, wx(6, "Héiven"), "MAPA: HAVEN", pb, 1030)
    elif name == "L7":
        head(im, T, t0, "LO QUE SIGUE", "CALENDARIO", fg, pb)
        for k, (cal, opp, mapa, tw, tm) in enumerate(((CAL_11, "D4", "SUMMIT", wx(7, "once"), wx(7, "Sámit")), (CAL_17, "D1", "ABYSS", wx(7, "diecisiete"), wx(7, "Ábis")))):
            x = 205 if k == 0 else 515; p = ease_back(prog(T, tw - .1, tw + .25), 1.4)
            if p <= 0: continue
            c = cal.resize((max(1, int(cal.width * .82 * p)), max(1, int(cal.height * .82 * p)))); paste(im, c, x, 520, clamp01(p * 2))
            q = ease_back(prog(T, tw + .25, tw + .55), 1.4)
            if q > 0:
                paste(im, logo("D2", int(78 * q), False, glow=True), x - 58, 760, clamp01(q * 2)); paste(im, logo(opp, int(78 * q), False), x + 58, 760, clamp01(q * 2))
                paste(im, text_layer("VS", ANTON(30), PUR), x, 760, clamp01(q * 2))
            pop(im, chip(mapa, PUR, WHITE, 26), x, 860, T, tm - .05, .3)
    elif name == "L8":
        tr = wx(8, "reinas") - .1
        pop(im, logo("D2", 200, True, glow=True), 360, 330, T, t0 + .05, .35)
        slam(im, "CONOCE A LAS", fit("CONOCE A LAS", 70), 360, 500, T, wx(8, "conoce") - .1, WHITE)
        slam(im, "REINAS", ANTON(150), 360, 610, T, tr, WHITE)
        pc = ease_back(prog(T, tr + .2, tr + .5), 1.2)
        if pc > 0:
            pst = POSTER.resize((260, int(260 * POSTER.height / POSTER.width)), Image.LANCZOS); fr = Image.new("RGBA", (pst.width + 10, pst.height + 10), WHITE + (255,)); fr.alpha_composite(pst, (5, 5))
            fr = fr.crop((0, 0, fr.width, 330)); paste(im, shadow(fr, 10, 10, .35), 360, 880, clamp01(pc * 2))
    return im

HITS = []
def hits():
    if not HITS: HITS.extend([.15, wx(0, "Ráis"), wx(0, "femenino")] + [SEG[f"L{i}"] + .1 for i in range(1, N)] + [wx(2, "corona"), wx(4, "junto"), wx(8, "reinas")])
    return HITS
def frame(T):
    name = [n for n in ORDER if T >= SEG[n]][-1]; idx = ORDER.index(name); img = scene(name, T); dc = T - SEG[name]
    nxt = SEG[ORDER[idx + 1]] if idx + 1 < len(ORDER) else DUR
    img = scale_about(img, 1 + .035 * clamp01(dc / max(1, nxt - SEG[name])), bg=WHITE + (255,))
    pb = name in PURPLE_SC and not (name == "L0" and wx(0, "Ráis") - .05 <= T < wx(0, "femenino") - .05)
    particles(img, T + idx * 7, WHITE if pb else LIL, .3)
    if idx % 2 == 0: brackets(img, dc, WHITE if pb else PUR, .8)
    paste(img, text_layer("@DuplexDragon_", SANS(600, 18), WHITE if pb else PUR), 40, 128, .7, "lm")
    if idx > 0 and dc < .18:
        p = dc / .18; lay = canvas(); d = ImageDraw.Draw(lay); x = lerp(-200, W + 900, p)
        d.polygon([(x - 900, 0), (x, 0), (x - 500, H), (x - 1400, H)], fill=PUR + (255,)); img.alpha_composite(lay)
    s = 1 + .06 * (1 - eo(clamp01(dc / .35))) if idx > 0 else 1; img = scale_about(img, s, bg=WHITE + (255,))
    S.HITS[:] = hits(); img = S.impact_fx(img, T)
    if T < .08: img = Image.blend(img, canvas(WHITE + (255,)), .7 * (1 - T / .08))
    if T > DUR - .6: img = Image.blend(img, canvas(WHITE + (255,)), prog(T, DUR - .6, DUR - .05))
    return img.convert("RGB")

def audio(out):
    SR = 48000; Ns = int(DUR * SR); vox = np.zeros((Ns, 2), np.float32)
    def rd(p):
        w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        return a.reshape(-1, 1).repeat(2, 1) if w.getnchannels() == 1 else a.reshape(-1, 2)
    for i, s in enumerate(LS):
        v = rd(os.path.join(PD, "voz", f"l{i:02d}.wav")); j = int(s * SR); n = min(len(v), Ns - j); vox[j:j + n] += v[:n]
    A = os.path.join(HERE, "..", "audio") + "/"; fx = np.zeros((Ns, 2), np.float32)
    Sx = {k: rd(A + k + ".48.wav") for k in ("pop", "impact", "shimmer", "boom", "braam", "hit808", "glitch", "swoosh", "cheer", "riser")}
    ev = [("braam", 0.0, .7), ("hit808", 0.0, .6)] + [("swoosh", SEG[n] - .2, .55) for n in ORDER[1:]] + [("hit808", h0, .6) for h0 in hits()]
    ev += [("pop", t0, .5) for t0 in (wx(1, "organiza"), wx(1, "primer"), wx(1, "Colombia"), wx(3, "cinco"), wx(3, "todos"), wx(3, "Después"), wx(4, "Fírles"), wx(4, "Panela"),
                                       wx(4, "Spáik"), wx(5, "placa"), wx(5, "audífonos"), wx(6, "nueve"), wx(6, "Héiven"), wx(7, "once"), wx(7, "diecisiete"))]
    ev += [("shimmer", wx(2, "corona"), .5), ("boom", wx(4, "junto"), .4), ("riser", SEG["L8"] - .3, .35), ("braam", wx(8, "reinas"), .5), ("cheer", wx(8, "reinas") + .1, .3)]
    for k_, t0, g in ev:
        s = Sx[k_]; j = max(0, int(t0 * SR)); n = min(len(s), Ns - j)
        if n > 0: fx[j:j + n] += s[:n] * g
    for name, arr in (("voz.wav", vox), ("sfx.wav", fx * .55)):
        w = wave.open(os.path.join(PD, name), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(arr, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(PD, "voz.wav"), "-filter_complex",
                    f"[0:a]loudnorm=I=-15:TP=-1.5:LRA=11,apad=whole_dur={DUR},atrim=0:{DUR}[o]", "-map", "[o]", "-ar", "48000", os.path.join(PD, "voz_pro.wav")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(PD, "voz_pro.wav"), "-stream_loop", "-1", "-i", SONG, "-i", os.path.join(PD, "sfx.wav"), "-filter_complex",
                    f"[0:a]asplit=2[vx][key];[1:a]aresample=48000,equalizer=f=3000:t=q:w=1.2:g=-4,volume=0.34[m];"
                    f"[m][key]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=350[md];"
                    f"[vx][md][2:a]amix=inputs=3:normalize=0:duration=first,atrim=0:{DUR},afade=t=out:st={DUR - 1.0}:d=1.0,alimiter=limit=0.95[a]",
                    "-map", "[a]", "-ar", "48000", out], check=True)

if __name__ == "__main__":
    a = sys.argv[1:]
    if "--preview" in a:
        ts = [float(x) for x in a[a.index("--preview") + 1].split(",")]
        ims = [frame(x).resize((W // 2, H // 2)) for x in ts]; sh = Image.new("RGB", (W // 2 * min(6, len(ims)), H // 2 * ((len(ims) + 5) // 6)))
        for k, x in enumerate(ims): sh.paste(x, ((k % 6) * W // 2, (k // 6) * H // 2))
        sh.save(os.path.join(PD, "preview.jpg"), quality=85); print("preview", {k: round(SEG[k], 2) for k in ORDER}, round(DUR, 2)); sys.exit()
    out = a[0]; mix = os.path.join(PD, "mezcla.wav"); audio(mix)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", mix,
           "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k", "-t", str(DUR),
           "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE); n = int(DUR * FPS)
    for k in range(n): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait(); print("OK", out, round(DUR, 2))
