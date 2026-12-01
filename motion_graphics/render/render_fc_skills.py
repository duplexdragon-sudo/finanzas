#!/usr/bin/env python3
"""5 trucos de FC 27 tecla por tecla (estilo guía Hush: morado/blanco, clip sincronizado con la voz y botones uno por uno).
Controles verificados: Dot Esports, Destructoid, Realsport101, Keymap (sep-nov 2026). Clips: comunidad (referencia de Carlos)."""
import os, sys, math, wave, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import render_smg as S, render_tenz_morado as TM
S.fade_bottom = TM.fade_bottom
from render_smg import (W, H, PUR, LIL, LILL, WHITE, INK, ANTON, IT, SANS, bg, shadow, clamp01, text_layer, paste, prog, eo, lerp, canvas,
                        scale_about, word, pop, ease_back, slam, ribbon, ring, stripes, particles, brackets, U, stamp)
import render_loud as L
import render_sen as SN
HERE = os.path.dirname(os.path.abspath(__file__)); PD = os.path.join(HERE, "..", "fc_skills"); FPS = 30
SONG = os.path.join(HERE, "..", "audio", "musica", "c9_ext84.wav"); SONG_AT = 0.0
GREEN = (46, 158, 79)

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
DUR = t + 1.3
SEG = {f"L{i}": (LS[i] - .1 if i else 0.0) for i in range(N)}
ORDER = sorted(SEG, key=SEG.get)
def wx(k, w_, n=0):
    hits = [st for w, st in WT[k] if w.strip(".,:;¿?¡!…").lower() == w_.lower()]
    return LS[k] + hits[min(n, len(hits) - 1)]

MAXW = 580
def fitf(txt, f, maxw=MAXW):
    while f.getlength(txt) > maxw and f.size > 18: f = ImageFont.truetype(f.path, f.size - 2)
    return f

# ---------- clips ----------
CL = os.path.join(PD, "clips"); _GC = {}
CR = {"A": (0, 240, 720, 880), "B": (0, 240, 720, 880), "C": (0, 240, 720, 880), "D": (0, 240, 720, 880), "E": (146, 345, 454, 554)}
SECT = {"A": (0.0, 2.18), "B": (2.27, 4.15), "C": (4.25, 6.58), "D": (6.68, 8.52), "E": (8.62, 9.98)}   # cada truco solo usa su parte
MOM = {"A": 0.85, "B": 2.75, "C": 5.0, "D": 7.35, "E": 9.0}                                              # segundo en que pasa el truco
CSIZE = (400, 488)
def gclip(st, dur, crop, size):
    key = (st, dur, crop, size)
    if key not in _GC:
        x, y, w, h = crop
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(st), "-t", str(dur), "-i", os.path.join(CL, "ref.mp4"), "-vf",
                              f"fps=30,crop={w}:{h}:{x}:{y},scale={size[0]}:{size[1]}:force_original_aspect_ratio=increase,crop={size[0]}:{size[1]},eq=contrast=1.06:saturation=1.08",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        a = np.frombuffer(raw, np.uint8).reshape(-1, size[1], size[0], 3).astype(np.float32)
        l = a.mean(3, keepdims=True) / 255; shd = np.clip(.55 - l, 0, .55) / .55
        _GC[key] = np.clip(a * (1 - .25 * shd) + np.array(PUR, np.float32) * .25 * shd, 0, 255).astype(np.uint8)
    return _GC[key]
def synclip(im, name, t_word, T, tcard, y=610, size=CSIZE):
    """El momento del truco (MOM) cae justo en la palabra; antes y después se repite solo la sección del truco."""
    lo, hi = SECT[name]; fr = gclip(lo, hi - lo, CR[name], size); n = len(fr); k0 = int((MOM[name] - lo) * 30)
    i = k0 + int((T - t_word) * 30); i %= n
    pc = ease_back(prog(T, tcard, tcard + .3), 1.2)
    if pc <= 0: return
    c = L.rcard(Image.fromarray(fr[i]).convert("RGBA"), 28, WHITE); s_ = lerp(.85, 1, pc)
    c = c.resize((int(c.width * s_), int(c.height * s_))); c._clip = True; paste(im, c, 360, y, clamp01(pc * 2))

# ---------- botones del control (marca: blanco con morado) ----------
def _base(w, h, rr):
    c = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(c); d.rounded_rectangle((0, 0, w - 1, h - 1), rr, fill=WHITE + (255,), outline=PUR + (255,), width=5); return c, d
def arrow(d, cx, cy, up, s, col):
    s2 = s * .5
    if up: d.polygon([(cx, cy - s), (cx - s2 * 1.4, cy - s * .1), (cx + s2 * 1.4, cy - s * .1)], fill=col); d.rectangle((cx - s * .22, cy - s * .15, cx + s * .22, cy + s), fill=col)
    else: d.polygon([(cx, cy + s), (cx - s2 * 1.4, cy + s * .1), (cx + s2 * 1.4, cy + s * .1)], fill=col); d.rectangle((cx - s * .22, cy - s, cx + s * .22, cy + s * .15), fill=col)
_CAP = {}
def cap(kind, sz=92):
    if (kind, sz) in _CAP: return _CAP[(kind, sz)]
    P = PUR + (255,)
    if kind in ("L1", "L2", "R1", "R2"):
        c, d = _base(int(sz * 1.3), sz, 26); d.text((c.width / 2, sz / 2), kind, font=ANTON(int(sz * .5)), fill=P, anchor="mm")
    elif kind in ("O", "X"):
        c = Image.new("RGBA", (sz, sz)); d = ImageDraw.Draw(c); d.ellipse((0, 0, sz - 1, sz - 1), fill=WHITE + (255,), outline=P, width=5); m = sz / 2; r = sz * .24
        if kind == "O": d.ellipse((m - r, m - r, m + r, m + r), outline=P, width=7)
        else: d.line((m - r, m - r, m + r, m + r), fill=P, width=8); d.line((m - r, m + r, m + r, m - r), fill=P, width=8)
    else:                                                      # stick derecho: RD (abajo), RU (arriba), R3 (presionar)
        c = Image.new("RGBA", (sz, sz)); d = ImageDraw.Draw(c); d.ellipse((0, 0, sz - 1, sz - 1), fill=WHITE + (255,), outline=P, width=5)
        m = sz / 2; r = sz * .3; d.ellipse((m - r, m - r, m + r, m + r), outline=P, width=4)
        if kind == "R3": d.text((m, m), "R3", font=ANTON(int(sz * .3)), fill=P, anchor="mm")
        else: arrow(d, m, m, kind == "RU", sz * .2, P)
    _CAP[(kind, sz)] = shadow(c, 8, 8, .3); return _CAP[(kind, sz)]
XB = {"L1": "LB", "L2": "LT", "R1": "RB", "R2": "RT", "O": "B", "X": "A", "RU": "STICK DER.", "RD": "STICK DER.", "R3": "R3"}
PSL = {"RU": "R ↑", "RD": "R ↓", "R3": "PRESIONA", "O": "CÍRCULO", "X": "EQUIS"}
def keys(im, T, items, y, purple_bg):
    """Botones que aparecen uno por uno justo cuando la voz los dice; debajo, la tecla de Xbox."""
    sz = 92; caps = [cap(k, sz) for k, _, _ in items]; gap = 50; tw = sum(c.width for c in caps) + gap * (len(caps) - 1); x = 360 - tw / 2
    fg = WHITE if purple_bg else PUR
    for i, ((k, t0, sep), c) in enumerate(zip(items, caps)):
        cx = x + c.width / 2; p = ease_back(prog(T, t0 - .1, t0 + .2), 1.6)
        if p > 0:
            on = T < (items[i + 1][1] - .1 if i + 1 < len(items) else 1e9)
            s_ = p * (1.08 if on else 1); cc = c.resize((max(1, int(c.width * s_)), max(1, int(c.height * s_)))); paste(im, cc, cx, y, clamp01(p * 2))
            paste(im, text_layer(XB[k] if XB[k].startswith("STICK") else "XBOX " + XB[k], SANS(700, 17), fg), cx, y + 66, clamp01(p * 2))
            if i > 0: paste(im, text_layer(sep, ANTON(54), fg), x - gap / 2, y - 2, clamp01(p * 2))
        x += c.width + gap

# ---------- piezas ----------
def star(sz, col):
    c = Image.new("RGBA", (sz, sz)); d = ImageDraw.Draw(c); m = sz / 2
    pts = [(m + (m if j % 2 == 0 else m * .45) * math.sin(j * math.pi / 5), m - (m if j % 2 == 0 else m * .45) * math.cos(j * math.pi / 5)) for j in range(10)]
    d.polygon(pts, fill=col + (255,)); return c
def stars(im, T, t0, n, y, col):
    for j in range(n):
        p = ease_back(prog(T, t0 + j * .07, t0 + j * .07 + .25), 1.8)
        if p > 0: s = star(34, col); s = s.resize((max(1, int(34 * p)),) * 2); paste(im, s, 360 + (j - (n - 1) / 2) * 42, y, clamp01(p * 2))
def chip(txt, col, fg, size=30): return SN.namechip(txt, col, fg, size)
def ball(sz, col):
    c = Image.new("RGBA", (sz, sz)); d = ImageDraw.Draw(c); d.ellipse((0, 0, sz - 1, sz - 1), outline=col + (255,), width=max(3, sz // 14)); m = sz / 2; r = sz * .2
    d.regular_polygon((m, m, r), 5, fill=col + (255,))
    for j in range(5):
        a = -math.pi / 2 + j * 2 * math.pi / 5; d.line((m + r * math.cos(a), m + r * math.sin(a), m + sz * .47 * math.cos(a), m + sz * .47 * math.sin(a)), fill=col + (255,), width=max(2, sz // 18))
    return c
def pad_icon(sz, col):
    c = Image.new("RGBA", (sz, int(sz * .7))); d = ImageDraw.Draw(c); h = c.height
    d.rounded_rectangle((sz * .12, h * .1, sz * .88, h * .62), int(h * .25), fill=col + (255,)); d.ellipse((0, h * .25, sz * .42, h * .98), fill=col + (255,)); d.ellipse((sz * .58, h * .25, sz, h * .98), fill=col + (255,))
    return c
def orbit(im, T, cx, cy, r, col, a=1.0):
    """Anillo FC 27: balones, estrellas y controles en un solo color girando alrededor del centro."""
    icons = [ball(54, col), star(46, col), pad_icon(58, col), ball(54, col), star(46, col), pad_icon(58, col)]
    for j, ic in enumerate(icons):
        ang = T * .9 + j * 2 * math.pi / len(icons); x = cx + r * math.cos(ang); y = cy + r * 1.05 * math.sin(ang)
        paste(im, ic.rotate(-T * 60 + j * 40, expand=True, resample=Image.BICUBIC), x, y, a * (.55 + .45 * (math.sin(ang) + 1) / 2))
def pur(T, name):
    im = Image.new("RGBA", (W, H), PUR + (255,)); stripes(im, T, SEG[name], WHITE); ring(im, 360, 640, 330, T * 1.5, LILL, .35); ring(im, 360, 640, 280, -T * 1.6, GREEN, .45, 3, 24); return im
def white(T): im = bg("w"); ring(im, 360, 640, 300, T * 1.4, GREEN, .35, 3, 22); return im
def flash(im, T, ts):
    tt = T - max([x for x in ts if x <= T] or [-9])
    return Image.blend(im, canvas(LILL + (255,)), .75 * (1 - tt / .12)) if 0 < tt < .12 and T > .3 else im
def title(im, T, t0, txt, col, y=300): slam(im, txt, fitf(txt, ANTON(84)), 360, y, T, t0, col)

TRUCOS = {   # escena: (número, nombre, estrellas o etiqueta, clip, botones, palabra del truco, chip final)
    "L1": (1, "RAINBOW CON ESTILO", 5, "A", lambda: [("L1", wx(1, "L"), ""), ("RD", wx(1, "abajo"), "+"), ("RU", wx(1, "arriba"), "›")], wx(1, "arriba"), None),
    "L2": (2, "SALTO DE BALÓN", 4, "B", lambda: [("L1", wx(2, "L"), ""), ("R3", wx(2, "presiona"), "+")], wx(2, "presiona"), ("SALTA LA BARRIDA", wx(2, "saltas"))),
    "L3": (3, "AMAGO GIGANTE", "NUEVO EN FC 27", "C", lambda: [("L2", wx(3, "L"), ""), ("O", wx(3, "círculo"), "+"), ("X", wx(3, "equis"), "›")], wx(3, "equis"), None),
    "L4": (4, "RAINBOW SIMPLE", 4, "D", lambda: [("RD", wx(4, "abajo"), ""), ("RU", wx(4, "arriba"), "›"), ("RU", wx(4, "arriba", 1), "›")], wx(4, "arriba", 1), ("POR ENCIMA DEL RIVAL", wx(4, "encima"))),
    "L5": (5, "CABEZAZO DE RODILLAS", "NUEVO EN FC 27", "E", lambda: [("L2", wx(5, "L"), ""), ("R2", wx(5, "R"), "+"), ("RU", wx(5, "arriba"), "+")], wx(5, "arriba"), ("REQUIERE ESTILO TRICKSTER", wx(5, "Necesitas"))),
}
PURPLE_SC = {"L1", "L3", "L5"}
def scene(name, T):
    t0 = SEG[name]
    if name == "L0":                                   # gancho: el tema primero, cortes de ~1 s con flash
        tb, tc, td = wx(0, "veintisiete") - .05, wx(0, "humillar") - .05, wx(0, "tecla") - .05
        if T < tb:
            im = pur(T, name); orbit(im, T, 360, 650, 285, WHITE, clamp01(T * 3))
            slam(im, "FC 27", ANTON(200), 360, 610, T, .05, WHITE)
            pop(im, chip("5 TRUCOS", WHITE, PUR, 40), 360, 760, T, .3, .3)
        elif T < tc:
            im = white(T); slam(im, "FC 27", ANTON(110), 360, 250, T, tb, PUR); synclip(im, "A", tb + .6, T, tb, 640)
        elif T < td:
            im = pur(T, name); slam(im, "HUMILLA", ANTON(110), 360, 250, T, tc, WHITE); synclip(im, "E", tc + .5, T, tc, 640)
        else:
            im = white(T); slam(im, "TECLA POR TECLA", fitf("TECLA POR TECLA", ANTON(84)), 360, 330, T, td, PUR)
            keys(im, T, [("L1", td + .15, ""), ("O", td + .35, "+"), ("RU", td + .55, "+")], 640, False)
            orbit(im, T, 360, 640, 300, PUR, .5)
        return flash(im, T, (tb, tc, td))
    if name in TRUCOS:
        n, nom, st, cl, it, tw, fin = TRUCOS[name]; pb = name in PURPLE_SC; fg = WHITE if pb else PUR
        im = pur(T, name) if pb else white(T)
        pop(im, chip(f"TRUCO {n}", GREEN, WHITE, 30), 360, 205, T, t0 + .05, .3)
        title(im, T, t0 + .1, nom, fg, 275)
        synclip(im, cl, tw, T, t0, 600)
        if isinstance(st, int): stars(im, T, t0 + .4, st, 880, fg)
        else: pop(im, chip(st, fg, PUR if pb else WHITE, 24), 360, 880, T, t0 + .4, .3)
        items = it(); keys(im, T, items, 975, pb)
        if fin: pop(im, chip(fin[0], GREEN, WHITE, 26), 360, 1085, T, fin[1] - .05, .3)
        return im
    return cta(T)

def cta(T):
    k = N - 1; t0 = SEG[f"L{k}"]; t = T - t0; im = white(T)
    word(im, "¿Cuál vas a", IT(400, 56), 360, 250, T, t0 + .1, INK); slam(im, "USAR PRIMERO?", fitf("USAR PRIMERO?", ANTON(110)), 360, 350, T, wx(k, "primero") - .15, PUR)
    tc = wx(k, "comentarios") - .1; tsh = wx(k, "compártelo") - .15
    tf = wx(k, "sígueme") - .1
    if T >= tf:                                                       # botón de seguir con la @
        b = Image.new("RGBA", (330, 96)); d = ImageDraw.Draw(b); d.rounded_rectangle((0, 0, 329, 95), 48, fill=PUR + (255,))
        d.text((165, 48), "+ SEGUIR", font=ANTON(52), fill=WHITE, anchor="mm"); b = shadow(b, 8, 8, .3)
        pop(im, b, 360, 560 + math.sin(T * 5) * 6, T, tf, .35); word(im, "@DuplexDragon_", IT(900, 40), 360, 665, T, tf + .1, PUR)
    else:
        ic, lb, t_ = (U.COMMENT, "comenta", tc) if T < tsh else (U.SHARE, "compártelo", tsh)
        if T >= tc: pop(im, ic, 360, 560 + math.sin(T * 5) * 10, T, t_, .35); word(im, lb, IT(900, 40), 360, 660, T, t_ + .05, PUR)
    ring(im, 360, 610, 250, T * 1.6, PUR, .25, 3, 22)
    for j, s_ in enumerate(("Controles: Dot Esports · Destructoid · Realsport101 · Keymap (FC 27)", "Clips: comunidad de EA SPORTS FC 27")):
        p = prog(t, 1 + j * .2, 1.4 + j * .2)
        if p > 0:
            tl = text_layer(s_, SANS(500, 15), WHITE); band = Image.new("RGBA", (tl.width + 24, tl.height + 8), INK + (190,)); band.alpha_composite(tl, (12, 4)); paste(im, band, 360, 1000 + j * 26, p)
    return im

SN.PURPLE_SC = PURPLE_SC
HITS = []
def hits():
    if not HITS:
        HITS.extend([.15, wx(0, "veintisiete"), wx(0, "humillar"), wx(0, "tecla")] + [SEG[f"L{i}"] + .1 for i in range(1, N)] + [TRUCOS[f"L{i}"][5] for i in range(1, 6)])
    return HITS
def frame(T):
    name = [n for n in ORDER if T >= SEG[n]][-1]; idx = ORDER.index(name); img = scene(name, T); dc = T - SEG[name]
    nxt = SEG[ORDER[idx + 1]] if idx + 1 < len(ORDER) else DUR
    img = scale_about(img, 1 + .035 * clamp01(dc / max(1, nxt - SEG[name])), bg=WHITE + (255,))
    pb = name in PURPLE_SC or (name == "L0" and (T < wx(0, "veintisiete") - .05 or wx(0, "humillar") - .05 <= T < wx(0, "tecla") - .05))
    particles(img, T + idx * 7, WHITE if pb else LIL, .3)
    if idx % 2 == 0: brackets(img, dc, WHITE if pb else PUR, .8)
    paste(img, text_layer("@DuplexDragon_", SANS(600, 18), WHITE if pb else PUR), 40, 150, .7, "lm")
    if idx > 0 and dc < .18:
        p = dc / .18; lay = canvas(); d = ImageDraw.Draw(lay); x = lerp(-200, W + 900, p)
        d.polygon([(x - 900, 0), (x, 0), (x - 500, H), (x - 1400, H)], fill=PUR + (255,)); img.alpha_composite(lay)
    s = 1 + .06 * (1 - eo(clamp01(dc / .35))) if idx > 0 else 1; img = scale_about(img, s, bg=WHITE + (255,))
    S.HITS[:] = hits(); img = S.impact_fx(img, T)
    if T < .08: img = Image.blend(img, canvas(WHITE + (255,)), .7 * (1 - T / .08))
    if T > DUR - .8: img = Image.blend(img, canvas(WHITE + (255,)), prog(T, DUR - .8, DUR - .1))
    return img.convert("RGB")

def audio(out):
    SR = 48000; Ns = int(DUR * SR); vox = np.zeros((Ns, 2), np.float32)
    def rd(p):
        w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        return a.reshape(-1, w.getnchannels()).repeat(3 - w.getnchannels(), 1) if w.getnchannels() == 1 else a.reshape(-1, 2)
    for i, s in enumerate(LS):
        v = rd(os.path.join(PD, "voz", f"l{i:02d}.wav")); j = int(s * SR); n = min(len(v), Ns - j); vox[j:j + n] += v[:n]
    A = os.path.join(HERE, "..", "audio") + "/"; fx = np.zeros((Ns, 2), np.float32)
    Sx = {k: rd(A + k + ".48.wav") for k in ("whoosh", "pop", "punch", "impact", "shimmer", "boom", "cheer", "braam", "hit808", "glitch", "swoosh", "riser", "crowd")}
    k = N - 1
    ev = [("braam", 0.0, .7), ("hit808", 0.0, .6)] + [("swoosh", SEG[n] - .2, .55) for n in ORDER[1:]] + [("hit808", h0, .6) for h0 in hits()] + [
        ("glitch", h0, .3) for h0 in hits()[:4]] + [("crowd", wx(0, "humillar"), .35)]
    for nm in TRUCOS:
        for kk, t0, _ in TRUCOS[nm][4](): ev.append(("pop", t0, .5))
        ev.append(("impact", TRUCOS[nm][5], .5))
    ev += [("cheer", TRUCOS["L5"][5] + .1, .3), ("pop", wx(k, "comentarios"), .6), ("pop", wx(k, "compártelo"), .6), ("shimmer", wx(k, "compártelo"), .4), ("pop", wx(k, "sígueme"), .7), ("boom", wx(k, "sígueme"), .35)]
    for k_, t0, g in ev:
        s = Sx[k_]; j = max(0, int(t0 * SR)); n = min(len(s), Ns - j)
        if n > 0: fx[j:j + n] += s[:n] * g
    for name, arr in (("voz.wav", vox), ("sfx.wav", fx * .55)):
        w = wave.open(os.path.join(PD, name), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(arr, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(PD, "voz.wav"), "-filter_complex",
                    f"[0:a]loudnorm=I=-15:TP=-1.5:LRA=11,apad=whole_dur={DUR},atrim=0:{DUR}[o]", "-map", "[o]", "-ar", "48000", os.path.join(PD, "voz_pro.wav")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(PD, "voz_pro.wav"), "-i", SONG, "-i", os.path.join(PD, "sfx.wav"), "-filter_complex",
                    f"[0:a]asplit=2[vx][key];[1:a]atrim=start={SONG_AT},asetpts=PTS-STARTPTS,aresample=48000,equalizer=f=3000:t=q:w=1.2:g=-4,volume=0.34[m];"
                    f"[m][key]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=350[md];"
                    f"[vx][md][2:a]amix=inputs=3:normalize=0:duration=first,atrim=0:{DUR},afade=t=out:st={DUR - 1.5}:d=1.5,alimiter=limit=0.95[a]",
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
