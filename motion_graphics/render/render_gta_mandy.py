#!/usr/bin/env python3
"""GTA VI: glitch para entrar a la casa de Mandy (estilo guía Hush, gancho en pantalla dividida como la referencia de Carlos).
Verificado: GTA VI salió el 19-nov-2026 (Rockstar). Mandy vive en Key Lento y aparece en la misión Pipework (IGN, VGC, Beebom).
El glitch lo mostró Pulcy (@Pulcys) en X (Sportskeeda, 29-nov-2026). No hay romance con Mandy (VGC, GTABase).
Las tomas con Mandy (ya difuminadas en la referencia) se usan con el difuminado que ya traen (así lo pidió Carlos)."""
import os, sys, math, wave, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import render_fc_skills as F
import render_smg as S
from render_smg import (W, H, PUR, LIL, LILL, WHITE, INK, ANTON, IT, SANS, bg, shadow, clamp01, text_layer, paste, prog, eo, lerp, canvas,
                        scale_about, word, pop, ease_back, slam, ring, stripes, particles, brackets, U)
import render_loud as L
HERE = os.path.dirname(os.path.abspath(__file__)); PD = os.path.join(HERE, "..", "gta1"); FPS = 30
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

# ---------- clips: solo la zona de juego (sin los subtítulos quemados ni el fondo borroso) ----------
F.CL = os.path.join(PD, "clips")
GP = (0, 255, 720, 695)
SECTS = {"puerta": (5.6, 8.6, 7.0), "van": (9.0, 10.4, 9.5), "tel": (12.4, 13.6, 12.9), "aereo": (14.2, 21.0, 16.0),
         "estaciona": (21.5, 26.0, 23.0), "meterse": (26.2, 30.0, 27.5), "agacha": (30.0, 34.0, 31.5), "telefono": (36.4, 38.0, 37.0),
         "atraviesa": (38.0, 41.0, 39.5), "adentro": (41.0, 49.0, 42.5)}
F.CR.clear(); F.SECT.clear(); F.MOM.clear()
for k, (a, b, m) in SECTS.items(): F.CR[k] = GP; F.SECT[k] = (a, b); F.MOM[k] = m
# tomas con Mandy: (inicio, fin, momento, recorte, zona a censurar en píxeles del recorte)
CENS = {"ducha": (0.3, 2.2, 1.2, (0, 515, 720, 460), (330, 0, 720, 460)),
        "pasillo": (2.65, 5.1, 3.6, (0, 250, 720, 690), (300, 100, 560, 590)),
        "pasillo2": (58.0, 61.9, 59.0, (0, 250, 720, 690), (310, 150, 545, 590))}
for k, (a, b, m, cr, _) in CENS.items(): F.CR[k] = cr; F.SECT[k] = (a, b); F.MOM[k] = m
def censor(name, size):
    """Pega el bloque CENSURADO dentro de cada cuadro del clip (queda como parte del clip, siempre encima de Mandy)."""
    a, b, m, (cx, cy, cw, ch), (x0, y0, x1, y1) = CENS[name]; key = (a, b - a, (cx, cy, cw, ch), size)
    if key in _CDONE: return
    fr = F.gclip(a, b - a, (cx, cy, cw, ch), size); s_ = max(size[0] / cw, size[1] / ch); ox, oy = (cw * s_ - size[0]) / 2, (ch * s_ - size[1]) / 2
    r = (max(0, int(x0 * s_ - ox)), max(0, int(y0 * s_ - oy)), min(size[0], int(x1 * s_ - ox)), min(size[1], int(y1 * s_ - oy)))
    blk = Image.new("RGBA", (r[2] - r[0], r[3] - r[1])); d = ImageDraw.Draw(blk); d.rounded_rectangle((0, 0, blk.width - 1, blk.height - 1), 16, fill=INK + (255,))
    d.rounded_rectangle((6, 6, blk.width - 7, blk.height - 7), 12, outline=PINK + (255,), width=4)
    t = text_layer("CENSURADO", ANTON(40), PINK); t = t.rotate(90 if blk.height > blk.width * 1.3 else 0, expand=True)
    if t.width > blk.width - 16: t = t.resize((blk.width - 16, int(t.height * (blk.width - 16) / t.width)))
    blk.alpha_composite(t, ((blk.width - t.width) // 2, (blk.height - t.height) // 2)); bl = np.asarray(blk.convert("RGB")); al = np.asarray(blk.getchannel("A"))[..., None] / 255.
    out = fr.copy().astype(np.float32); sub = out[:, r[1]:r[3], r[0]:r[2]]; out[:, r[1]:r[3], r[0]:r[2]] = sub * (1 - al) + bl * al
    F._GC[key] = out.astype(np.uint8); _CDONE.add(key)
_CDONE = set()
CS = (500, 482)
def clip(im, name, t_word, T, tcard, y=600, size=CS):
    F.synclip(im, name, t_word, T, tcard, y, size)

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

PURPLE_SC = {"L1", "L3", "L5", "L7"}
def scene(name, T):
    t0 = SEG[name]
    if name == "L0":                                   # gancho como la referencia: pantalla dividida + tarjeta de título
        im = pur(T, name)
        clip(im, "aereo", 16.0 - 14.2 + .2, T, 0.0, 362, (560, 380))
        p = prog(T, .5, 1.0)                           # recuadro rojo que marca el lado de la casa
        if p > 0:
            lay = canvas(); d = ImageDraw.Draw(lay); a = int(255 * clamp01(p * 2)) if T < 4 else 255; pulse = 4 * math.sin(T * 8)
            d.rounded_rectangle((250 - pulse, 362 - pulse, 470 + pulse, 537 + pulse), 14, outline=(255, 60, 40, a), width=7); im.alpha_composite(lay)
        tc = Image.new("RGBA", (600, 118)); d = ImageDraw.Draw(tc); d.rounded_rectangle((0, 0, 599, 117), 18, fill=WHITE + (255,))
        d.text((300, 36), "CÓMO ENTRAR A LA CASA", font=fit("CÓMO ENTRAR A LA CASA", 46, 560), fill=PUR, anchor="mm")
        d.text((300, 86), "DE MANDY EN GTA 6", font=fit("DE MANDY EN GTA 6", 46, 560), fill=PINK, anchor="mm")
        pop(im, shadow(tc, 8, 8, .3), 360, 628, T, .15, .3)
        clip(im, "ducha", wx(0, "Mandy"), T, .3, 895, (560, 380))
        return flash(im, T, (wx(0, "glitch") - .05,))
    pb = name in PURPLE_SC; fg = WHITE if pb else PUR; im = pur(T, name) if pb else white(T)
    if name == "L1":
        tm = wx(1, "misión") - .05
        head(im, T, t0, "LO NORMAL", "PUERTA CERRADA", fg)
        if T < tm: clip(im, "puerta", wx(1, "cerrada"), T, t0)
        else: clip(im, "pasillo", wx(1, "entrar"), T, tm)
        note(im, T, wx(1, "misión"), "SOLO ENTRAS CON UNA MISIÓN", False)
        return flash(im, T, (tm,))
    elif name == "L2":
        tt = wx(2, "teléfono") - .05
        head(im, T, t0, "EL TRUCO", "UN CARRO + TU TELÉFONO", fg)
        if T < tt: clip(im, "van", wx(2, "carro"), T, t0)
        else: clip(im, "tel", wx(2, "teléfono") + .3, T, tt)
        note(im, T, wx(2, "puerta"), "SIN PASAR POR LA PUERTA", True)
        return flash(im, T, (tt,))
    elif name == "L3":
        head(im, T, t0, "PASO 1", "LA CASA DE MANDY", fg); clip(im, "aereo", wx(3, "azul"), T, t0)
        note(im, T, wx(3, "Ki"), "KEY LENTO · MISIÓN PIPEWORK")
    elif name == "L4":
        head(im, T, t0, "PASO 2", "ESTACIONA EN DIAGONAL", fg); clip(im, "estaciona", wx(4, "diagonal"), T, t0)
        note(im, T, wx(4, "izquierdo"), "LADO IZQUIERDO, JUNTO A LA VENTANA", y=915)
        note(im, T, wx(4, "espacio"), "DEJA UN ESPACIO CONTRA LA PARED", y=975)
    elif name == "L5":
        ta = wx(5, "agáchate") - .05
        head(im, T, t0, "PASO 3", "MÉTETE Y AGÁCHATE", fg)
        if T < ta: clip(im, "meterse", wx(5, "métete"), T, t0)
        else: clip(im, "agacha", wx(5, "pared"), T, ta)
        note(im, T, wx(5, "pared"), "PEGADO A LA PARED, MIRANDO A LA CASA")
        return flash(im, T, (ta,))
    elif name == "L6":
        head(im, T, t0, "PASO 4 · LO CLAVE", "SACA EL TELÉFONO", fg); clip(im, "telefono", wx(6, "teléfono") + .2, T, t0)
        note(im, T, wx(6, "mismo"), "AHÍ MISMO, SIN MOVERTE")
    elif name == "L7":
        ta = wx(7, "adentro") - .05
        head(im, T, t0, "RESULTADO", "ATRAVIESA LA PARED", fg)
        if T < ta: clip(im, "atraviesa", wx(7, "atraviesa"), T, t0)
        else: clip(im, "adentro", wx(7, "invitación"), T, ta)
        note(im, T, wx(7, "adentro"), "ADENTRO SIN INVITACIÓN", True)
        return flash(im, T, (ta,))
    elif name == "L8":
        tr = wx(8, "no", 1) - .05
        head(im, T, t0, "OJO", "TEN PACIENCIA", fg)
        if T < tr: clip(im, "adentro", wx(8, "romance") - 2.0, T, t0)
        else: clip(im, "pasillo2", wx(8, "Mandy"), T, tr)
        note(im, T, wx(8, "intentos"), "PUEDE TOMAR VARIOS INTENTOS", y=915)
        note(im, T, wx(8, "romance"), "NO HAY ROMANCE CON MANDY", False, y=975)
        return flash(im, T, (tr,))
    else:
        return cta(T)
    return im

def cta(T):
    k = N - 1; t0 = SEG[f"L{k}"]; t = T - t0; im = white(T)
    word(im, "¿Lo vas a", IT(400, 56), 360, 250, T, t0 + .1, INK); slam(im, "INTENTAR?", ANTON(130), 360, 355, T, wx(k, "intentar") - .15, PUR)
    tc = wx(k, "comentarios") - .1; tsh = wx(k, "compártelo") - .15; tf = wx(k, "sígueme") - .1
    if T >= tf:
        b = Image.new("RGBA", (330, 96)); d = ImageDraw.Draw(b); d.rounded_rectangle((0, 0, 329, 95), 48, fill=PUR + (255,))
        d.text((165, 48), "+ SEGUIR", font=ANTON(52), fill=WHITE, anchor="mm"); b = shadow(b, 8, 8, .3)
        pop(im, b, 360, 560 + math.sin(T * 5) * 6, T, tf, .35); word(im, "@DuplexDragon_", IT(900, 40), 360, 665, T, tf + .1, PUR)
    elif T >= tc:
        ic, lb, t_ = (U.COMMENT, "comenta", tc) if T < tsh else (U.SHARE, "compártelo", tsh)
        pop(im, ic, 360, 560 + math.sin(T * 5) * 10, T, t_, .35); word(im, lb, IT(900, 40), 360, 660, T, t_ + .05, PUR)
    ring(im, 360, 610, 250, T * 1.6, PUR, .25, 3, 22)
    for j, s_ in enumerate(("Fuentes: Rockstar Games · IGN · VGC · Sportskeeda", "Glitch: Pulcy (@Pulcys) · Clips: comunidad de GTA VI")):
        p = prog(t, 1 + j * .2, 1.4 + j * .2)
        if p > 0:
            tl = text_layer(s_, SANS(500, 15), WHITE); band = Image.new("RGBA", (tl.width + 24, tl.height + 8), INK + (190,)); band.alpha_composite(tl, (12, 4)); paste(im, band, 360, 1000 + j * 26, p)
    return im

HITS = []
def hits():
    if not HITS: HITS.extend([.15, wx(0, "glitch")] + [SEG[f"L{i}"] + .1 for i in range(1, N)] + [wx(2, "teléfono"), wx(6, "teléfono"), wx(7, "adentro")])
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
    ev = [("braam", 0.0, .7), ("hit808", 0.0, .6), ("glitch", wx(0, "glitch"), .5)] + [("swoosh", SEG[n] - .2, .55) for n in ORDER[1:]] + [("hit808", h0, .6) for h0 in hits()]
    ev += [("pop", t0, .5) for t0 in (wx(1, "misión"), wx(2, "puerta"), wx(3, "Ki"), wx(4, "izquierdo"), wx(4, "espacio"), wx(5, "pared"), wx(6, "mismo"), wx(7, "adentro"), wx(8, "intentos"), wx(8, "romance"))]
    ev += [("glitch", wx(7, "atraviesa"), .5), ("impact", wx(6, "teléfono"), .5), ("boom", wx(7, "adentro"), .4),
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
