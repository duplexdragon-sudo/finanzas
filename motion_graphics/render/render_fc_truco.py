#!/usr/bin/env python3
"""Truco de FC 27: volea de exterior (R3 y luego L2 + L1 + círculo), estilo guía Hush, tecla por tecla.
Controles verificados: R3 = levantar el balón (Flick Up for Volley), L2 + ○ = tiro de exterior/flair, L1 + ○ = tiro picado
(Dot Esports, FIFPlay, MrGeek, nov 2026). Clip: @sunnyvsthegame."""
import os, sys, math, wave, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import render_fc_skills as F
import render_smg as S
from render_smg import (W, H, PUR, LIL, LILL, WHITE, INK, ANTON, IT, SANS, bg, shadow, clamp01, text_layer, paste, prog, eo, lerp, canvas,
                        scale_about, word, pop, ease_back, slam, ring, stripes, particles, brackets, U, stamp)
import render_loud as L
HERE = os.path.dirname(os.path.abspath(__file__)); PD = os.path.join(HERE, "..", "fc2"); FPS = 30
SONG = os.path.join(HERE, "..", "audio", "musica", "c9_ext84.wav"); GREEN = F.GREEN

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

# ---------- clip (sin los íconos, el minimapa ni la placa final del creador) ----------
F.CL = os.path.join(PD, "clips")
CS = (520, 400)
F.CR.clear(); F.CR.update({"banda": (70, 440, 482, 370), "remate": (230, 450, 482, 370), "viaje": (0, 380, 482, 370), "gol": (190, 130, 520, 400)})
F.SECT.clear(); F.SECT.update({"banda": (2.25, 4.18), "remate": (5.1, 7.0), "viaje": (7.05, 10.85), "gol": (10.95, 12.9)})
F.MOM.clear(); F.MOM.update({"banda": 3.0, "remate": 6.1, "viaje": 9.3, "gol": 11.4})
def clip(im, name, t_word, T, tcard, y=575): F.synclip(im, name, t_word, T, tcard, y, CS)

# ---------- botones (PlayStation y Xbox) ----------
_C = {}
def cap(kind, sz=92):
    if kind in ("LT", "LB"):
        if (kind, sz) not in _C:
            c = Image.new("RGBA", (int(sz * 1.3), sz)); d = ImageDraw.Draw(c); d.rounded_rectangle((0, 0, c.width - 1, sz - 1), 26, fill=WHITE + (255,), outline=PUR + (255,), width=5)
            d.text((c.width / 2, sz / 2), kind, font=ANTON(int(sz * .5)), fill=PUR + (255,), anchor="mm"); _C[(kind, sz)] = shadow(c, 8, 8, .3)
        return _C[(kind, sz)]
    if kind in ("B", "RS"):
        if (kind, sz) not in _C:
            c = Image.new("RGBA", (sz, sz)); d = ImageDraw.Draw(c); d.ellipse((0, 0, sz - 1, sz - 1), fill=WHITE + (255,), outline=PUR + (255,), width=5)
            if kind == "RS": m = sz / 2; r = sz * .3; d.ellipse((m - r, m - r, m + r, m + r), outline=PUR + (255,), width=4)
            d.text((sz / 2, sz / 2), kind, font=ANTON(int(sz * (.5 if kind == "B" else .3))), fill=PUR + (255,), anchor="mm"); _C[(kind, sz)] = shadow(c, 8, 8, .3)
        return _C[(kind, sz)]
    return F.cap(kind, sz)
LBL = {"R3": "PRESIONA", "L2": "MANTÉN", "L1": "MANTÉN", "O": "DISPARA", "RS": "PRESIONA", "LT": "MANTÉN", "LB": "MANTÉN", "B": "DISPARA"}
def keys(im, T, items, y, purple_bg, lbl=True):
    sz, gap = (78, 34) if len(items) >= 4 else (92, 50); caps = [cap(k, sz) for k, _, _ in items]; tw = sum(c.width for c in caps) + gap * (len(caps) - 1); x = 360 - tw / 2
    fg = WHITE if purple_bg else PUR
    for i, ((k, t0, sep), c) in enumerate(zip(items, caps)):
        cx = x + c.width / 2; p = ease_back(prog(T, t0 - .1, t0 + .2), 1.6)
        if p > 0:
            on = T < (items[i + 1][1] - .1 if i + 1 < len(items) else 1e9)
            s_ = p * (1.08 if on else 1); cc = c.resize((max(1, int(c.width * s_)), max(1, int(c.height * s_)))); paste(im, cc, cx, y, clamp01(p * 2))
            if lbl: paste(im, text_layer(LBL[k], SANS(700, 15 if sz < 90 else 17), fg), cx, y + sz * .72, clamp01(p * 2))
            if i > 0: paste(im, text_layer(sep, ANTON(54), fg), x - gap / 2, y - 2, clamp01(p * 2))
        x += c.width + gap

def pur(T, name):
    im = Image.new("RGBA", (W, H), PUR + (255,)); stripes(im, T, SEG[name], WHITE); ring(im, 360, 640, 330, T * 1.5, LILL, .35); ring(im, 360, 640, 280, -T * 1.6, GREEN, .45, 3, 24); return im
white = F.white
def flash(im, T, ts):
    tt = T - max([x for x in ts if x <= T] or [-9])
    return Image.blend(im, canvas(LILL + (255,)), .75 * (1 - tt / .12)) if 0 < tt < .12 and T > .3 else im
def fit(txt, size, maxw=580):
    f = ANTON(size)
    while f.getlength(txt) > maxw and size > 20: size -= 2; f = ANTON(size)
    return f
def head(im, T, t0, chip_txt, title, fg):
    pop(im, F.chip(chip_txt, GREEN, WHITE, 30), 360, 205, T, t0 + .05, .3); slam(im, title, fit(title, 84), 360, 275, T, t0 + .1, fg)

PURPLE_SC = {"L1", "L3", "L5"}
def is_purple(name, T):
    if name == "L0": return T < tB() or tC() <= T
    return name in PURPLE_SC
def tB(): return wx(0, "Mbappé") - .05
def tC(): return wx(0, "tecla") - .05
def scene(name, T):
    t0 = SEG[name]
    if name == "L0":                                         # gancho: FC 27 + el golazo primero
        if T < tB():
            im = pur(T, name); slam(im, "FC 27", ANTON(120), 360, 240, T, .05, WHITE); clip(im, "remate", .9, T, 0.0, 575)
            pop(im, F.chip("GOLAZO DE EXTERIOR", GREEN, WHITE, 32), 360, 870, T, .35, .3)
        elif T < tC():
            im = white(T); slam(im, "MBAPPÉ", ANTON(120), 360, 240, T, tB(), PUR); clip(im, "gol", tB() + .4, T, tB(), 575)
        else:
            im = pur(T, name); slam(im, "TECLA POR TECLA", fit("TECLA POR TECLA", 84), 360, 330, T, tC(), WHITE)
            keys(im, T, [("R3", tC() + .15, ""), ("L2", tC() + .35, "›"), ("L1", tC() + .5, "+"), ("O", tC() + .65, "+")], 640, True, False)
            F.orbit(im, T, 360, 640, 330, WHITE, .4) if False else None
        return flash(im, T, (tB(), tC()))
    pb = name in PURPLE_SC; fg = WHITE if pb else PUR; im = pur(T, name) if pb else white(T)
    if name == "L1":
        head(im, T, t0, "PASO 1", "LEVANTA EL BALÓN", fg); clip(im, "banda", wx(1, "R"), T, t0)
        keys(im, T, [("R3", wx(1, "R"), "")], 880, pb); pop(im, F.chip("CORRE POR LA BANDA", GREEN, WHITE, 26), 360, 1035, T, wx(1, "banda") - .05, .3)
    elif name == "L2":
        head(im, T, t0, "PASO 2", "VOLEA DE EXTERIOR", fg); clip(im, "remate", wx(2, "círculo"), T, t0)
        keys(im, T, [("L2", wx(2, "L"), ""), ("L1", wx(2, "L", 1), "+"), ("O", wx(2, "círculo"), "+")], 880, pb)
        pop(im, F.chip("SIN DEJARLO CAER", GREEN, WHITE, 26), 360, 1035, T, wx(2, "sin") - .05, .3)
    elif name == "L3":
        head(im, T, t0, "POR QUÉ FUNCIONA", "EXTERIOR + PICADO", fg); clip(im, "viaje", wx(3, "picado"), T, t0)
        keys(im, T, [("L2", wx(3, "L"), ""), ("L1", wx(3, "L", 1), "+")], 880, pb, False)
        for j, (txt, tw) in enumerate((("L2 = EXTERIOR", wx(3, "exterior")), ("L1 = TIRO PICADO", wx(3, "picado")))):
            pop(im, F.chip(txt, GREEN, WHITE, 26), 360, 975 + j * 58, T, tw - .05, .3)
    elif name == "L4":
        head(im, T, t0, "EN XBOX", "MISMO TRUCO", fg); clip(im, "remate", wx(4, "B", 1), T, t0)
        keys(im, T, [("RS", wx(4, "R"), ""), ("LT", wx(4, "L"), "›"), ("LB", wx(4, "L", 1), "+"), ("B", wx(4, "B", 1), "+")], 880, pb)
    elif name == "L5":
        head(im, T, t0, "RESULTADO", "¡GOLAZO!", fg); clip(im, "gol", wx(5, "golazo"), T, t0)
    else:
        return cta(T)
    return im

def cta(T):
    k = N - 1; t0 = SEG[f"L{k}"]; t = T - t0; im = white(T)
    word(im, "¿Lo vas a", IT(400, 56), 360, 250, T, t0 + .1, INK); slam(im, "PROBAR?", ANTON(130), 360, 355, T, wx(k, "probar") - .15, PUR)
    tc = wx(k, "comentarios") - .1; tsh = wx(k, "compártelo") - .15; tf = wx(k, "sígueme") - .1
    if T >= tf:
        b = Image.new("RGBA", (330, 96)); d = ImageDraw.Draw(b); d.rounded_rectangle((0, 0, 329, 95), 48, fill=PUR + (255,))
        d.text((165, 48), "+ SEGUIR", font=ANTON(52), fill=WHITE, anchor="mm"); b = shadow(b, 8, 8, .3)
        pop(im, b, 360, 560 + math.sin(T * 5) * 6, T, tf, .35); word(im, "@DuplexDragon_", IT(900, 40), 360, 665, T, tf + .1, PUR)
    elif T >= tc:
        ic, lb, t_ = (U.COMMENT, "comenta", tc) if T < tsh else (U.SHARE, "compártelo", tsh)
        pop(im, ic, 360, 560 + math.sin(T * 5) * 10, T, t_, .35); word(im, lb, IT(900, 40), 360, 660, T, t_ + .05, PUR)
    ring(im, 360, 610, 250, T * 1.6, PUR, .25, 3, 22)
    for j, s_ in enumerate(("Controles: Dot Esports · FIFPlay · MrGeek (FC 27)", "Clip: @sunnyvsthegame")):
        p = prog(t, 1 + j * .2, 1.4 + j * .2)
        if p > 0:
            tl = text_layer(s_, SANS(500, 15), WHITE); band = Image.new("RGBA", (tl.width + 24, tl.height + 8), INK + (190,)); band.alpha_composite(tl, (12, 4)); paste(im, band, 360, 1000 + j * 26, p)
    return im

HITS = []
def hits():
    if not HITS: HITS.extend([.15, tB() + .05, tC() + .05] + [SEG[f"L{i}"] + .1 for i in range(1, N)] + [wx(1, "R"), wx(2, "círculo"), wx(5, "golazo")])
    return HITS
def frame(T):
    name = [n for n in ORDER if T >= SEG[n]][-1]; idx = ORDER.index(name); img = scene(name, T); dc = T - SEG[name]
    nxt = SEG[ORDER[idx + 1]] if idx + 1 < len(ORDER) else DUR
    img = scale_about(img, 1 + .035 * clamp01(dc / max(1, nxt - SEG[name])), bg=WHITE + (255,))
    pb = is_purple(name, T)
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
        return a.reshape(-1, 1).repeat(2, 1) if w.getnchannels() == 1 else a.reshape(-1, 2)
    for i, s in enumerate(LS):
        v = rd(os.path.join(PD, "voz", f"l{i:02d}.wav")); j = int(s * SR); n = min(len(v), Ns - j); vox[j:j + n] += v[:n]
    A = os.path.join(HERE, "..", "audio") + "/"; fx = np.zeros((Ns, 2), np.float32)
    Sx = {k: rd(A + k + ".48.wav") for k in ("pop", "impact", "shimmer", "boom", "cheer", "braam", "hit808", "glitch", "swoosh", "crowd")}
    k = N - 1
    ev = [("braam", 0.0, .7), ("hit808", 0.0, .6)] + [("swoosh", SEG[n] - .2, .55) for n in ORDER[1:]] + [("hit808", h0, .6) for h0 in hits()] + [("glitch", h0, .3) for h0 in hits()[:3]]
    ev += [("pop", t0, .5) for t0 in (wx(1, "R"), wx(2, "L"), wx(2, "L", 1), wx(2, "círculo"), wx(3, "exterior"), wx(3, "picado"), wx(4, "R"), wx(4, "L"), wx(4, "L", 1), wx(4, "B", 1))]
    ev += [("impact", wx(2, "círculo"), .5), ("crowd", wx(5, "golazo") - .2, .5), ("cheer", wx(5, "golazo"), .4), ("boom", wx(5, "golazo"), .4),
           ("pop", wx(k, "comentarios"), .6), ("pop", wx(k, "compártelo"), .6), ("pop", wx(k, "sígueme"), .7), ("shimmer", wx(k, "sígueme"), .4)]
    for k_, t0, g in ev:
        s = Sx[k_]; j = max(0, int(t0 * SR)); n = min(len(s), Ns - j)
        if n > 0: fx[j:j + n] += s[:n] * g
    for name, arr in (("voz.wav", vox), ("sfx.wav", fx * .55)):
        w = wave.open(os.path.join(PD, name), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(arr, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(PD, "voz.wav"), "-filter_complex",
                    f"[0:a]loudnorm=I=-15:TP=-1.5:LRA=11,apad=whole_dur={DUR},atrim=0:{DUR}[o]", "-map", "[o]", "-ar", "48000", os.path.join(PD, "voz_pro.wav")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(PD, "voz_pro.wav"), "-i", SONG, "-i", os.path.join(PD, "sfx.wav"), "-filter_complex",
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
