#!/usr/bin/env python3
"""GTA VI: Grotti Cheetah 1010 y garaje gratis (los 5 murales 1010). Estilo guía Hush, gancho como la referencia de Carlos.
Verificado: post de Snapmatic "New 1010 X Grotti Collab" en el capítulo 3 (se puede perder al pasar al 4); 5 murales con la Cámara
(tocar arriba en la cruceta; mantener abre WAiNK y no cuenta); garaje Southside Storage al sur de Salton, junto a Slator Towing Inc,
código 1010 (la referencia decía 0101: error). Premio: '95 Grotti Cheetah edición 1010 + garaje. Fuentes: IGN, KeenGamer, Game Rant,
Dalil Games, The Games Wiki (nov-2026). Sin la cámara del creador ni sus subtítulos."""
import os, sys, math, wave, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import render_fc_skills as F
import render_smg as S
from render_smg import (W, H, PUR, LIL, LILL, WHITE, INK, ANTON, IT, SANS, bg, shadow, clamp01, text_layer, paste, prog, eo, lerp, canvas,
                        scale_about, word, pop, ease_back, slam, ring, stripes, particles, brackets, U)
import render_loud as L
HERE = os.path.dirname(os.path.abspath(__file__)); PD = os.path.join(HERE, "..", "gta2"); FPS = 30
SONG = os.path.join(HERE, "..", "audio", "musica", "c9_ext84.wav")
PINK, ORANGE = (255, 79, 163), (255, 138, 61)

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
    if not hits: raise KeyError((k, w_))
    return LS[k] + hits[min(n, len(hits) - 1)]

# ---------- clips: solo juego (sin la cámara del creador, sus subtítulos ni sus letreros) ----------
F.CL = os.path.join(PD, "clips")
G = (0, 130, 576, 600); WIDE = (0, 362, 576, 368); TOP = (0, 330, 576, 400); STATS = (0, 130, 576, 560)
SECTS = {"carro": (0.0, 2.1, 1.0, TOP), "lucia": (2.2, 3.0, 2.6, TOP), "carro2": (3.2, 6.0, 4.5, WIDE), "stats": (6.2, 8.9, 7.5, STATS),
         "snap": (9.2, 11.8, 11.0, G), "aereo": (13.0, 15.9, 14.0, G), "map1": (16.0, 16.9, 16.4, G), "m1": (17.0, 20.6, 19.5, G),
         "map2": (21.0, 22.9, 21.8, G), "m2": (23.0, 28.9, 27.5, G), "map3": (29.0, 30.9, 29.8, G), "m3": (31.0, 32.9, 32.3, G),
         "map4": (33.0, 34.9, 33.8, G), "m4": (35.0, 36.9, 35.8, G), "map5": (37.0, 38.9, 37.8, G), "tren": (39.1, 44.9, 42.0, WIDE),
         "msg": (45.0, 47.9, 46.5, G), "mapa": (48.0, 49.9, 48.8, G), "puerta": (50.0, 50.9, 50.4, G), "teclado": (51.0, 51.9, 51.4, G),
         "premio": (53.2, 57.0, 55.0, G)}
F.CR.clear(); F.SECT.clear(); F.MOM.clear()
for k, (a, b, m, cr) in SECTS.items(): F.CR[k] = cr; F.SECT[k] = (a, b); F.MOM[k] = m
CS = (480, 500); CW = (540, 356)
def clip(im, name, t_word, T, tcard, y=600, size=None):
    size = size or (CW if F.CR[name] in (WIDE, TOP) else CS); F.synclip(im, name, t_word, T, tcard, y, size)

# ---------- piezas GTA (un solo color) ----------
def car_icon(sz, col):
    c = Image.new("RGBA", (sz, int(sz * .6))); d = ImageDraw.Draw(c); h = c.height; f = col + (255,)
    d.rounded_rectangle((0, h * .35, sz - 1, h * .78), int(h * .15), fill=f); d.polygon([(sz * .2, h * .38), (sz * .32, h * .05), (sz * .7, h * .05), (sz * .82, h * .38)], fill=f)
    for x in (.24, .76): d.ellipse((sz * x - h * .2, h * .6, sz * x + h * .2, h * 1.0 - 1), fill=f)
    return c
def phone_icon(sz, col):
    c = Image.new("RGBA", (int(sz * .55), sz)); d = ImageDraw.Draw(c); d.rounded_rectangle((0, 0, c.width - 1, sz - 1), int(sz * .12), outline=col + (255,), width=max(3, sz // 12))
    d.ellipse((c.width / 2 - sz * .05, sz * .82, c.width / 2 + sz * .05, sz * .92), fill=col + (255,)); return c
def orbit(im, T, cx, cy, r, col, a=1.0):
    icons = [F.star(48, col), car_icon(70, col), phone_icon(60, col), F.star(48, col), car_icon(70, col), phone_icon(60, col)]
    for j, ic in enumerate(icons):
        ang = T * .9 + j * 2 * math.pi / len(icons); x = cx + r * math.cos(ang); y = cy + r * 1.05 * math.sin(ang)
        paste(im, ic.rotate(-T * 40 + j * 40, expand=True, resample=Image.BICUBIC), x, y, a * (.55 + .45 * (math.sin(ang) + 1) / 2))
def pur(T, name):
    im = Image.new("RGBA", (W, H), PUR + (255,)); stripes(im, T, SEG[name], WHITE); ring(im, 360, 640, 330, T * 1.5, LILL, .35); ring(im, 360, 640, 280, -T * 1.6, PINK, .5, 3, 24); return im
def white(T): im = bg("w"); ring(im, 360, 640, 300, T * 1.4, PINK, .4, 3, 22); return im
def flash(im, T, ts):
    tt = T - max([x for x in ts if x <= T] or [-9])
    return Image.blend(im, canvas(LILL + (255,)), .75 * (1 - tt / .12)) if 0 < tt < .12 and T > .3 else im
def fit(txt, size, maxw=580):
    f = ANTON(size)
    while f.getlength(txt) > maxw and size > 20: size -= 2; f = ANTON(size)
    return f
def chip(txt, col=PINK, fg=WHITE, size=28): return F.chip(txt, col, fg, size)
def head(im, T, t0, chip_txt, title, fg):
    pop(im, chip(chip_txt, PINK, WHITE, 30), 360, 205, T, t0 + .05, .3); slam(im, title, fit(title, 84), 360, 275, T, t0 + .1, fg)
def tick(ok, sz=56, col=PUR):
    c = Image.new("RGBA", (sz, sz)); d = ImageDraw.Draw(c); d.ellipse((0, 0, sz - 1, sz - 1), fill=(PINK if not ok else (46, 158, 79)) + (255,))
    if ok: d.line((sz * .25, sz * .52, sz * .43, sz * .7, sz * .76, sz * .32), fill=WHITE + (255,), width=7)
    else: d.line((sz * .3, sz * .3, sz * .7, sz * .7), fill=WHITE + (255,), width=7); d.line((sz * .3, sz * .7, sz * .7, sz * .3), fill=WHITE + (255,), width=7)
    return shadow(c, 6, 6, .3)
def note(im, T, t0, txt, ok=None, y=930):
    """Chip con la explicación debajo del clip (con ✓ o ✗ si aplica)."""
    c = chip(txt, PINK, WHITE, 28)
    if ok is not None:
        tk = tick(ok, c.height - 6); cc = Image.new("RGBA", (c.width + tk.width + 12, max(c.height, tk.height))); cc.alpha_composite(tk, (0, (cc.height - tk.height) // 2)); cc.alpha_composite(c, (tk.width + 12, (cc.height - c.height) // 2)); c = cc
    pop(im, c, 360, y, T, t0 - .05, .3)

PURPLE_SC = {"L1", "L3", "L5", "L7", "L9"}
def two(im, T, t0, ta, n1, n2, w1, w2):
    """Dos clips en la misma escena: el segundo entra con flash en la palabra ta."""
    if T < ta: clip(im, n1, w1, T, t0)
    else: clip(im, n2, w2, T, ta)
MUR = {"L4": (1, "PARLOR APARTMENTS", "map1", "m1", ("Rókrich", 0), [("ROCKRIDGE · FOTO AL EDIFICIO REDONDO", "redondo", None)]),
       "L5": (2, "PIKER FINANCIAL CENTER", "map2", "m2", ("antena", 0), [("SUBE A LA ANTENA", "antena", None), ("FOTO AL TECHO PINTADO", "techo", True)]),
       "L6": (3, "NEW QUAY PLAZA", "map3", "m3", ("azotea", 0), [("ESQUINA NOROESTE DE LA AZOTEA", "noroeste", None)]),
       "L7": (4, "OCEAN BEACH", "map4", "m4", ("Eflúvia", 0), [("JUNTO AL BAR EFFLUVIA", "Eflúvia", None), ("FOTO DEBAJO DEL PARQUEADERO", "parqueadero", True)]),
       "L8": (5, "CROSSTOWN", "map5", "tren", ("tren", 0), [("ESPERA EL TREN PINTADO", "tren", True), ("SI NO SE DETIENE, NO CUENTA", "cuenta", False)])}
def scene(name, T):
    t0 = SEG[name]
    if name == "L0":                                   # gancho como la referencia: el carro primero, tarjeta de título y "gratis"
        im = pur(T, name); tl = wx(0, "garaje") - .05
        if T < tl: clip(im, "carro", wx(0, "exclusivo"), T, 0.0, 360, (560, 390))
        else: clip(im, "lucia", wx(0, "garaje") + .3, T, tl, 360, (560, 390))
        tc = Image.new("RGBA", (600, 118)); d = ImageDraw.Draw(tc); d.rounded_rectangle((0, 0, 599, 117), 18, fill=WHITE + (255,))
        d.text((300, 36), "GROTTI CHEETAH EXCLUSIVO", font=fit("GROTTI CHEETAH EXCLUSIVO", 46, 560), fill=PUR, anchor="mm")
        d.text((300, 86), "+ GARAJE PROPIO", font=fit("+ GARAJE PROPIO", 46, 560), fill=PINK, anchor="mm")
        pop(im, shadow(tc, 8, 8, .3), 360, 628, T, .15, .3)
        clip(im, "carro2", wx(0, "gratis"), T, .3, 875, (560, 370))
        tg = wx(0, "gratis") - .05
        if T >= tg: pop(im, chip("100 % GRATIS", PINK, WHITE, 40), 360, 1085, T, tg, .3)
        return flash(im, T, (tl, tg))
    pb = name in PURPLE_SC; fg = WHITE if pb else PUR; im = pur(T, name) if pb else white(T)
    if name == "L1":
        head(im, T, t0, "PASO 1 · CAPÍTULO 3", "ABRE SNAPMATIC", fg); clip(im, "snap", wx(1, "Grotti"), T, t0)
        note(im, T, wx(1, "artista"), "NEW 1010 X GROTTI COLLAB")
    elif name == "L2":
        head(im, T, t0, "OJO", "SE PUEDE PERDER", fg); clip(im, "aereo", wx(2, "perder"), T, t0)
        note(im, T, wx(2, "cuatro"), "HAZLO ANTES DEL CAPÍTULO 4", False)
    elif name == "L3":
        head(im, T, t0, "PASO 2", "FOTO A 5 MURALES", fg); clip(im, "m1", wx(3, "cámara"), T, t0)
        note(im, T, wx(3, "cruceta"), "TOCA ARRIBA EN LA CRUCETA: CÁMARA", True, y=915)
        note(im, T, wx(3, "Uéink"), "MANTENERLO ABRE WAINK: NO CUENTA", False, y=975)
    elif name in MUR:
        n, ttl, mp, cl, (wd, k_), notes = MUR[name]; ta = wx(int(name[1:]), wd, k_) - .05; li = int(name[1:])
        head(im, T, t0, f"MURAL {n}/5", ttl, fg)
        if T < ta: clip(im, mp, ta, T, t0)
        else: clip(im, cl, wx(li, notes[-1][1]), T, ta)
        for j, (txt, w_, ok) in enumerate(notes): note(im, T, wx(li, w_), txt, ok, y=(915 + 60 * j) if len(notes) > 1 else 930)
        return flash(im, T, (ta,))
    elif name == "L9":
        ta = wx(9, "garaje") - .05
        head(im, T, t0, "EL PREMIO", "LA PISTA", fg); two(im, T, t0, ta, "msg", "mapa", wx(9, "mensaje"), wx(9, "Sléitor"))
        note(im, T, wx(9, "Sléitor"), "SUR DE SALTON · SLATOR TOWING INC")
        return flash(im, T, (ta,))
    elif name == "L10":
        ta = wx(10, "Chíta") - .05
        head(im, T, t0, "PASO FINAL", "CÓDIGO 1010", fg); two(im, T, t0, ta, "teclado", "premio", wx(10, "código"), wx(10, "garaje"))
        note(im, T, wx(10, "código"), "CÓDIGO: 1 0 1 0", True, y=915); note(im, T, wx(10, "garaje"), "CHEETAH + GARAJE GRATIS", True, y=975)
        return flash(im, T, (ta,))
    else:
        return cta(T)
    return im

def cta(T):
    k = N - 1; t0 = SEG[f"L{k}"]; t = T - t0; im = white(T)
    word(im, "¿Ya lo", IT(400, 56), 360, 250, T, t0 + .1, INK); slam(im, "TIENES?", ANTON(130), 360, 355, T, wx(k, "tienes") - .15, PUR)
    tc = wx(k, "comentarios") - .1; tsh = wx(k, "compártelo") - .15; tf = wx(k, "sígueme") - .1
    if T >= tf:
        b = Image.new("RGBA", (330, 96)); d = ImageDraw.Draw(b); d.rounded_rectangle((0, 0, 329, 95), 48, fill=PUR + (255,))
        d.text((165, 48), "+ SEGUIR", font=ANTON(52), fill=WHITE, anchor="mm"); b = shadow(b, 8, 8, .3)
        pop(im, b, 360, 560 + math.sin(T * 5) * 6, T, tf, .35); word(im, "@DuplexDragon_", IT(900, 40), 360, 665, T, tf + .1, PUR)
    elif T >= tc:
        ic, lb, t_ = (U.COMMENT, "comenta", tc) if T < tsh else (U.SHARE, "compártelo", tsh)
        pop(im, ic, 360, 560 + math.sin(T * 5) * 10, T, t_, .35); word(im, lb, IT(900, 40), 360, 660, T, t_ + .05, PUR)
    ring(im, 360, 610, 250, T * 1.6, PUR, .25, 3, 22)
    for j, s_ in enumerate(("Fuentes: IGN · KeenGamer · Game Rant · Dalil Games", "Clips: comunidad de GTA VI")):
        p = prog(t, 1 + j * .2, 1.4 + j * .2)
        if p > 0:
            tl = text_layer(s_, SANS(500, 15), WHITE); band = Image.new("RGBA", (tl.width + 24, tl.height + 8), INK + (190,)); band.alpha_composite(tl, (12, 4)); paste(im, band, 360, 1000 + j * 26, p)
    return im

HITS = []
def hits():
    if not HITS: HITS.extend([.15, wx(0, "garaje"), wx(0, "gratis")] + [SEG[f"L{i}"] + .1 for i in range(1, N)] + [wx(10, "Chíta")])
    return HITS
def frame(T):
    name = [n for n in ORDER if T >= SEG[n]][-1]; idx = ORDER.index(name); img = scene(name, T); dc = T - SEG[name]
    nxt = SEG[ORDER[idx + 1]] if idx + 1 < len(ORDER) else DUR
    img = scale_about(img, 1 + .035 * clamp01(dc / max(1, nxt - SEG[name])), bg=WHITE + (255,))
    pb = name in PURPLE_SC or name == "L0"
    particles(img, T + idx * 7, WHITE if pb else LIL, .3)
    if idx % 2 == 0: brackets(img, dc, WHITE if pb else PUR, .8)
    paste(img, text_layer("@DuplexDragon_", SANS(600, 18), WHITE if pb else PUR), 40, 128, .7, "lm")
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
        return a.reshape(-1, 1).repeat(2, 1) if w.getnchannels() == 1 else a.reshape(-1, 2)
    for i, s in enumerate(LS):
        v = rd(os.path.join(PD, "voz", f"l{i:02d}.wav")); j = int(s * SR); n = min(len(v), Ns - j); vox[j:j + n] += v[:n]
    A = os.path.join(HERE, "..", "audio") + "/"; fx = np.zeros((Ns, 2), np.float32)
    Sx = {k: rd(A + k + ".48.wav") for k in ("pop", "impact", "shimmer", "boom", "braam", "hit808", "glitch", "swoosh", "whoosh")}
    k = N - 1
    ev = [("braam", 0.0, .7), ("hit808", 0.0, .6)] + [("swoosh", SEG[n] - .2, .55) for n in ORDER[1:]] + [("hit808", h0, .6) for h0 in hits()]
    ev += [("pop", t0, .5) for t0 in (wx(1, "artista"), wx(2, "cuatro"), wx(3, "cruceta"), wx(3, "Uéink"), wx(9, "Sléitor"), wx(10, "código"))]
    ev += [("shimmer", wx(i, "foto") , .3) for i in (4, 7)] + [("boom", wx(10, "Chíta"), .45), ("shimmer", wx(0, "gratis"), .4), ("glitch", wx(0, "garaje"), .4),
           ("pop", wx(k, "comentarios"), .6), ("pop", wx(k, "compártelo"), .6), ("pop", wx(k, "sígueme"), .7), ("shimmer", wx(k, "sígueme"), .4)]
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
