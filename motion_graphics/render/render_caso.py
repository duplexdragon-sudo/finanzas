#!/usr/bin/env python3
"""Estilo 'tablero de investigación' (ingeniería inversa del video 3): un tablero de corcho sobre una mesa oscura,
la cámara viaja en continuo de un papel a otro con poca profundidad de campo y luz cálida desde arriba.
Caso real: BONK (fallo oficial de Riot, 24 nov 2026)."""
import os, sys, math, json, wave, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); PD = os.path.join(HERE, "..", "caso"); F = os.path.join(HERE, "..", "fonts")
W, H, FPS = 720, 1280, 30
MONO = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", s)
MONOR = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", s)
HAND = lambda s: ImageFont.truetype(os.path.join(F, "permanent-marker.ttf"), s)
ANTON = lambda s: ImageFont.truetype(os.path.join(F, "anton-400-normal.ttf"), s)
SANS = lambda s: ImageFont.truetype(os.path.join(F, "poppins-600-normal.ttf"), s)
LINEN, DOLPHIN, AMETHYST = (253, 241, 226), (101, 90, 124), (171, 146, 191)      # paleta 1 de Carlos
MERINO, ROCK, VENICE = (245, 238, 221), (132, 179, 206), (22, 88, 123)          # paleta 2 de Carlos
RED = VENICE; INK = (40, 36, 52); PUR = DOLPHIN
GLOOCK = lambda s: ImageFont.truetype(os.path.join(F, "gloock-400.ttf"), s)
rng = np.random.default_rng(7)

# ---------- voz y tiempos ----------
N = len(json.load(open(os.path.join(PD, "guion.json")))); LS, DL = [], []; t = .4
for i in range(N):
    w = wave.open(os.path.join(PD, "voz", f"l{i:02d}.wav")); d = w.getnframes() / w.getframerate(); LS.append(t); DL.append(d); t += d + .25
DUR = t + 1.2

# ---------- piezas de papel ----------
def noise_tex(w, h, base, amt=10):
    n = rng.normal(0, amt, (h, w, 1)); a = np.clip(np.array(base, np.float32)[None, None] + n, 0, 255).astype(np.uint8)
    return Image.fromarray(a, "RGB").convert("RGBA")
def paper(w, h, base=LINEN):
    p = noise_tex(w, h, base, 6); d = ImageDraw.Draw(p)
    st = Image.new("RGBA", (w, h)); ds = ImageDraw.Draw(st)
    for _ in range(3):                                          # manchas suaves de papel viejo (en capa aparte)
        x, y, r = rng.integers(0, w), rng.integers(0, h), rng.integers(40, 160); ds.ellipse((x - r, y - r, x + r, y + r), fill=(120, 95, 60, 22))
    p.alpha_composite(st.filter(ImageFilter.GaussianBlur(30)))
    return p
def text(d, xy, s, f, fill=INK, anchor="la"): d.text(xy, s, font=f, fill=fill, anchor=anchor)
def doc_expediente():
    p = paper(620, 800); d = ImageDraw.Draw(p)
    text(d, (40, 40), "VALORANT ESPORTS · EMEA", MONOR(20), (90, 80, 70))
    text(d, (40, 70), "Gambino 19", GLOOCK(76), DOLPHIN); d.line((40, 150, 580, 150), fill=INK, width=3)
    rows = [("CASO", "BONK (trampa)"), ("TORNEO", "VCT EMEA Kickoff"), ("", "Open Qualifier #1"), ("FECHAS", "6-7 NOV 2026"), ("FALTA", "TRAMPA"), ("NORMA", "Art. 4.3 Código Global")]
    for k, (a, b) in enumerate(rows):
        y = 190 + k * 70; text(d, (40, y), a, MONO(26), (110, 100, 90)); text(d, (230, y), b, MONOR(28))
    d.line((40, 640, 580, 640), fill=(120, 110, 100), width=2); text(d, (40, 670), "Fuente: Riot Games", MONOR(22), (110, 100, 90))
    text(d, (40, 710), "Competitive Operations", MONOR(22), (110, 100, 90)); return p
def sticky(lines, w=420, h=380, col=(246, 222, 110), size=58):
    p = noise_tex(w, h, col, 5); d = ImageDraw.Draw(p); y = h / 2 - (len(lines) - 1) * size * .62
    for k, ln in enumerate(lines): text(d, (w / 2, y + k * size * 1.2), ln, HAND(size), (40, 34, 30), "mm")
    return p
def polaroid_text(title, sub, lines):
    p = Image.new("RGBA", (520, 620), MERINO + (255,)); d = ImageDraw.Draw(p)
    ph = noise_tex(460, 440, VENICE, 8); dd = ImageDraw.Draw(ph)
    text(dd, (230, 150), title, GLOOCK(110), LINEN, "mm"); text(dd, (230, 270), sub, SANS(34), (220, 220, 220), "mm")
    for k, ln in enumerate(lines): text(dd, (230, 340 + k * 44), ln, MONOR(28), (200, 200, 200), "mm")
    p.alpha_composite(ph, (30, 30)); text(d, (260, 545), "eliminados por BONK", HAND(38), (40, 34, 30), "mm"); return p
def silhouette(w, h, bg=ROCK):
    im = noise_tex(w, h, bg, 6); d = ImageDraw.Draw(im); cx = w / 2
    d.ellipse((cx - w * .2, h * .16, cx + w * .2, h * .5), fill=VENICE); d.rounded_rectangle((cx - w * .38, h * .52, cx + w * .38, h * 1.1), w * .2, fill=VENICE)
    for k in range(4):                                           # regla de altura de foto policial
        y = h * .12 + k * h * .2; d.line((w - 60, y, w - 10, y), fill=(200, 200, 200), width=3); text(d, (w - 70, y), str(72 - k * 2), MONOR(20), (210, 210, 210), "rm")
    return im
def mugshot(name, role, w=420):
    p = Image.new("RGBA", (w, int(w * 1.3)), MERINO + (255,)); s = silhouette(w - 40, int(w * 1.0)); p.alpha_composite(s, (20, 20))
    d = ImageDraw.Draw(p); text(d, (w / 2, w * 1.08), name, HAND(int(w * .1)), (40, 34, 30), "mm"); text(d, (w / 2, w * 1.2), role, MONOR(int(w * .06)), (90, 80, 70), "mm"); return p
def evidencia():
    p = paper(600, 700, MERINO); d = ImageDraw.Draw(p)
    text(d, (40, 26), "Evidencia #1", GLOOCK(52), DOLPHIN); d.line((40, 90, 560, 90), fill=INK, width=3)
    m = noise_tex(520, 420, DOLPHIN, 6); dm = ImageDraw.Draw(m)
    for (x0, y0, x1, y1) in ((40, 40, 300, 160), (320, 40, 480, 260), (40, 200, 260, 380), (290, 290, 480, 380)): dm.rectangle((x0, y0, x1, y1), outline=(150, 160, 170), width=4)
    for x, y in ((120, 100), (380, 150), (150, 300), (420, 330), (230, 240)): dm.ellipse((x - 14, y - 14, x + 14, y + 14), fill=ROCK)
    text(dm, (260, 210), "RIVALES EN VIVO", MONO(26), (230, 230, 230), "mm")
    p.alpha_composite(m, (40, 120)); text(d, (40, 570), "Software no autorizado", MONOR(26)); text(d, (40, 610), "en el PC del coach", MONOR(26)); return p
def sentencia():
    p = paper(640, 820, LINEN); d = ImageDraw.Draw(p)
    text(d, (40, 26), "Resolución oficial", GLOOCK(54), DOLPHIN); d.line((40, 96, 600, 96), fill=INK, width=3)
    names = ["Massimo#365 (coach)", "WaddlesThePig", "kubfu", "Corsa", "Kaaru", "deqadz"]
    for k, n in enumerate(names): text(d, (40, 130 + k * 52), f"- {n}", MONOR(28)); text(d, (600, 130 + k * 52), "48 MESES", MONO(26), RED, "ra")
    text(d, (40, 470), "Suspensión de todas las", MONOR(26)); text(d, (40, 508), "competencias de Riot.", MONOR(26))
    st = Image.new("RGBA", (520, 170)); ds = ImageDraw.Draw(st); ds.rounded_rectangle((6, 6, 514, 164), 16, outline=RED + (230,), width=10)
    text(ds, (260, 86), "SANCIONADOS", GLOOCK(64), RED + (230,), "mm"); st = st.rotate(-9, expand=True, resample=Image.BICUBIC); p.alpha_composite(st, (40, 560)); return p
def regla():
    p = paper(520, 380, MERINO); d = ImageDraw.Draw(p)
    text(d, (30, 30), "ART. 4.3 - TRAMPA", MONO(32)); d.line((30, 80, 490, 80), fill=INK, width=2)
    for k, ln in enumerate(["Participar sabiendo,", "permitir o ayudar a", "hacer trampa también", "es una violación."]): text(d, (30, 110 + k * 50), ln, MONOR(30))
    return p

def place(board, piece, cx, cy, rot, pin=True, pin_col=VENICE):
    pc = piece.rotate(rot, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", pc.size, (0, 0, 0, 0)); sh.putalpha(pc.getchannel("A").point(lambda v: int(v * .55)).filter(ImageFilter.GaussianBlur(14)))
    board.alpha_composite(sh, (int(cx - pc.width / 2 + 14), int(cy - pc.height / 2 + 22))); board.alpha_composite(pc, (int(cx - pc.width / 2), int(cy - pc.height / 2)))
    if pin:
        d = ImageDraw.Draw(board); px, py = cx, cy - piece.height / 2 + 26
        d.ellipse((px - 22 + 6, py - 22 + 8, px + 22 + 6, py + 22 + 8), fill=(0, 0, 0, 90)); d.ellipse((px - 20, py - 20, px + 20, py + 20), fill=pin_col + (255,))
        d.ellipse((px - 8, py - 12, px + 2, py - 2), fill=(255, 255, 255, 140))
    return (cx, cy - piece.height / 2 + 26)

# ---------- el tablero ----------
BW, BH = 2600, 3600
def build():
    table = noise_tex(BW, BH, (12, 52, 74), 9); dt = ImageDraw.Draw(table)
    for y in range(0, BH, 18): dt.line((0, y, BW, y + rng.integers(-6, 6)), fill=(8, 40, 58, 70), width=3)   # vetas de madera
    cork = noise_tex(2200, 3200, DOLPHIN, 12)
    sp = np.asarray(cork).copy(); m = rng.random(sp.shape[:2]) < .03; sp[m, :3] = sp[m, :3] * .7; cork = Image.fromarray(sp)
    frame = Image.new("RGBA", (2280, 3280), AMETHYST + (255,)); frame.alpha_composite(cork, (40, 40))
    sh = Image.new("RGBA", frame.size, (0, 0, 0, 0)); sh.putalpha(Image.new("L", frame.size, 140)); sh = sh.filter(ImageFilter.GaussianBlur(30))
    table.alpha_composite(sh, (180, 200)); table.alpha_composite(frame, (160, 160)); b = table; P = {}
    tit = paper(1300, 300, LINEN); dti = ImageDraw.Draw(tit); text(dti, (650, 120), "Gambino 19", GLOOCK(190), DOLPHIN, "mm"); text(dti, (650, 245), "INVESTIGACIÓN · CASO BONK", MONO(40), VENICE, "mm")
    place(b, tit, 1300, 330, -1)
    P["exp"] = (760, 820); P["pin_exp"] = place(b, doc_expediente(), 760, 820, -3)
    P["fecha"] = (1620, 600); place(b, sticky(["6-7 NOV", "2026"], 420, 360, AMETHYST, 70), 1620, 600, 5)
    P["aurora"] = (1700, 1260); place(b, polaroid_text("AURORA", "con Derke", ["(campeón de Masters)", "BONK ganó 2-1", "Bind 15-13"]), 1700, 1260, 4)
    P["reporte"] = (720, 1600); place(b, sticky(["REPORTES", "DE TRAMPA", "-> ANTICHEAT"], 460, 400, ROCK, 54), 720, 1600, -6)
    P["coach"] = (1300, 1880); P["pin_coach"] = place(b, mugshot("Massimo#365", "HEAD COACH", 440), 1300, 1880, -2)
    P["evid"] = (1880, 2060); place(b, evidencia(), 1880, 2060, 3)
    P["dq"] = (620, 2240); place(b, sticky(["8 NOV", "DESCALIFICADOS", "y partidos", "rejugados"], 460, 440, AMETHYST, 52), 620, 2240, 4)
    pl = [("WaddlesThePig", 520, 2860, -4), ("kubfu", 930, 2950, 3), ("Corsa", 1340, 2880, -2), ("Kaaru", 1750, 2950, 4), ("deqadz", 2140, 2860, -3)]
    pins = []
    for n, x, y, r in pl: pins.append(place(b, mugshot(n, "JUGADOR", 330), x, y, r))
    P["jug"] = (1330, 2900)
    d = ImageDraw.Draw(b)
    for px, py in pins:                                          # hilos rojos del coach a cada jugador
        for o in (0, 2): d.line((P["pin_coach"][0], P["pin_coach"][1] + o, px, py + o), fill=ROCK + (255,), width=5)
    place(b, regla(), 2060, 2560, -5, pin_col=DOLPHIN)
    return b, P
B, P = build()
# la sentencia va encima de todo, al final: se dibuja en su propia capa para que "caiga" sobre el tablero
SENT = sentencia()

# ---------- cámara ----------
KEY = [  # (frase, centro x, centro y, ancho visible, giro)
    (0, 1300, 1150, 1500, 0), (0, 760, 820, 900, -2), (1, 1620, 600, 760, 3), (2, 1700, 1260, 820, 2), (3, 720, 1600, 820, -3),
    (4, 1300, 1880, 820, -1), (5, 1880, 2060, 820, 2), (6, 620, 2240, 820, 2), (7, 1330, 2500, 1900, 0), (8, 1300, 1500, 1150, 0), (9, 1300, 1800, 2500, 0)]
def cam(T):
    pts = [(.0 if k == 0 else LS[KEY[k][0]] - .2, KEY[k]) for k in range(len(KEY))]
    pts[1] = (1.2, KEY[1]); pts[-1] = (LS[9] + .6, KEY[-1])
    for (ta, a), (tb, b_) in zip(pts, pts[1:]):
        if T <= tb:
            hold = ta + .5 * (tb - ta)                               # se queda quieta (con deriva lenta) y luego viaja
            p = 0 if T < hold else (T - hold) / max(.01, tb - hold); p = p * p * (3 - 2 * p)
            v = [a[i] + (b_[i] - a[i]) * p for i in (1, 2, 3, 4)]; drift = (T - ta) * 10
            return v[0] + drift, v[1] - drift * .4, v[2] * (1 - .02 * min(1, (T - ta) / 3)), v[3], p
    a = pts[-1][1]; e = T - pts[-1][0]; return a[1] + e * 25, a[2] - e * 30, a[3] * (1 - .05 * e), a[4] + e * .8, 0
def frame(T):
    cx, cy, vw, rot, moving = cam(T); vh = vw * H / W; tilt = .09                 # inclinación: la parte de arriba se ve más lejos
    sx, sy = vw / 2, vh / 2; c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    def R(dx, dy): return (cx + dx * c - dy * s, cy + dx * s + dy * c)
    quad = R(-sx * (1 + tilt), -sy) + R(-sx * (1 - tilt * .3), sy) + R(sx * (1 - tilt * .3), sy) + R(sx * (1 + tilt), -sy)
    src = B
    if T > LS[8] - .1:                                           # la sentencia cae sobre el tablero
        p = min(1, (T - (LS[8] - .1)) / .35); src = B.copy(); sc = 1.6 - .6 * (p * p * (3 - 2 * p))
        sp = SENT.rotate(-2, expand=True, resample=Image.BICUBIC); sp = sp.resize((int(sp.width * sc), int(sp.height * sc)))
        sh = Image.new("RGBA", sp.size); sh.putalpha(sp.getchannel("A").point(lambda v: int(v * .6 * p)).filter(ImageFilter.GaussianBlur(20)))
        src.alpha_composite(sh, (int(1300 - sp.width / 2 + 30 * sc), int(1500 - sp.height / 2 + 40 * sc))); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * min(1, p * 2))))
        src.alpha_composite(sp, (int(1300 - sp.width / 2), int(1500 - sp.height / 2)))
    im = src.transform((W, H), Image.QUAD, quad, resample=Image.BICUBIC).convert("RGB")
    a = np.asarray(im).astype(np.float32)                         # profundidad de campo + luz cálida desde arriba
    bl = np.asarray(im.filter(ImageFilter.GaussianBlur(5 + 6 * moving))).astype(np.float32)
    yy, xx = np.mgrid[:H, :W]; dist = np.sqrt(((xx - W / 2) / (W * .55)) ** 2 + ((yy - H * .46) / (H * .42)) ** 2)
    k = np.clip((dist - .45) / .5, 0, 1)[..., None]; a = a * (1 - k) + bl * k
    light = np.clip(1.12 - .5 * dist, .3, 1.12)[..., None]; a = a * light
    a = np.clip(a + rng.normal(0, 2.5, (H, W, 1)), 0, 255).astype(np.uint8)
    out = Image.fromarray(a).convert("RGBA"); d = ImageDraw.Draw(out)
    d.text((40, 175), "@DuplexDragon_", font=SANS(18), fill=(255, 255, 255, 170), anchor="lm")
    if T < .1: out = Image.blend(out, Image.new("RGBA", (W, H), (0, 0, 0, 255)), 1 - T / .1)
    if T > DUR - .9: out = Image.blend(out, Image.new("RGBA", (W, H), (0, 0, 0, 255)), min(1, (T - (DUR - .9)) / .8))
    return out.convert("RGB")

def audio(out):
    SR = 48000; Ns = int(DUR * SR); vox = np.zeros((Ns, 2), np.float32); A = os.path.join(HERE, "..", "audio") + "/"
    def rd(p):
        w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
    for i, s in enumerate(LS):
        v = rd(os.path.join(PD, "voz", f"l{i:02d}.wav")); j = int(s * SR); n = min(len(v), Ns - j); vox[j:j + n] += v[:n]
    fx = np.zeros((Ns, 2), np.float32)
    ev = [("swoosh", LS[i] - .5, .35) for i in range(1, N)] + [("impact", LS[8] - .05, .6), ("boom", LS[8], .4), ("riser", LS[8] - 1.6, .25), ("clink", LS[4] + .3, .3)]
    for k_, t0, g in ev:
        s = rd(A + k_ + ".48.wav"); j = max(0, int(t0 * SR)); n = min(len(s), Ns - j)
        if n > 0: fx[j:j + n] += s[:n] * g
    for nm, arr in (("voz.wav", vox), ("sfx.wav", fx * .5)):
        w = wave.open(os.path.join(PD, nm), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(arr, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    song = os.path.join(HERE, "..", "audio", "musica", "c9_tiktok.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(PD, "voz.wav"), "-i", song, "-i", os.path.join(PD, "sfx.wav"), "-filter_complex",
                    f"[0:a]loudnorm=I=-14:TP=-1.5:LRA=9,asplit=2[vx][key];[1:a]atrim=start=0,asetpts=PTS-STARTPTS,aresample=48000,lowpass=f=3500,volume=0.22[m];[m][key]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=350[md];"
                    f"[vx][md][2:a]amix=inputs=3:normalize=0:duration=first,atrim=0:{DUR},afade=t=out:st={DUR - 1.2}:d=1.2,alimiter=limit=0.95[a]", "-map", "[a]", "-ar", "48000", out], check=True)

if __name__ == "__main__":
    a = sys.argv[1:]
    if "--preview" in a:
        ts = [float(x) for x in a[a.index("--preview") + 1].split(",")]; ims = [frame(x).resize((W // 2, H // 2)) for x in ts]
        sh = Image.new("RGB", (W // 2 * min(6, len(ims)), H // 2 * ((len(ims) + 5) // 6)))
        for k, x in enumerate(ims): sh.paste(x, ((k % 6) * W // 2, (k // 6) * H // 2))
        sh.save(os.path.join(HERE, "preview.jpg"), quality=85); print("preview ok", round(DUR, 2), [round(x, 1) for x in LS]); sys.exit()
    out = a[0]; mix = os.path.join(PD, "mezcla.wav"); audio(mix)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", mix, "-map", "0:v", "-map", "1:a",
                          "-c:a", "aac", "-b:a", "256k", "-t", str(DUR), "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait(); print("OK", out, round(DUR, 2))
