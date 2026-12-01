#!/usr/bin/env python3
"""Prueba del efecto "espejo roto" para la presentación del roster de Xynapse: el póster se agrieta, estalla en pedazos,
la jugadora sale volando hacia la cámara y entra su clip."""
import os, sys, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render_smg as S
from render_smg import W, H, PUR, LIL, LILL, WHITE, INK, ANTON, SANS, paste, prog, eo, lerp, clamp01, canvas, ease_back, text_layer, shadow, stripes, ring, particles
import render_sen as SN
import render_loud as L
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "xyn")
FPS, DUR = 30, 4.4
POS = Image.open(os.path.join(D, "roster.png")).convert("RGBA"); PW = 460; POS = POS.resize((PW, int(POS.height * PW / POS.width)), Image.LANCZOS)
PX, PY = 360 - PW // 2, 640 - POS.height // 2
GIRL = Image.open(os.path.join(D, "girl_c.png")).convert("RGBA"); GIRL = GIRL.crop(GIRL.getbbox())
XE = Image.open(os.path.join(HERE, "..", "..", "..", "..", "..", "..", "home", "user", "finanzas", "motion_graphics", "marcas", "marca_xe.png")) if False else Image.open("/home/user/finanzas/motion_graphics/marcas/marca_xe.png").convert("RGBA")
XE = XE.resize((120, 120), Image.LANCZOS)
IMP = (208, 434)                      # punto del golpe (cara de la jugadora en el póster)
T_CRACK, T_BREAK = .7, 1.15

# ---------- pedazos del espejo: anillos radiales alrededor del golpe ----------
random.seed(7)
angs = sorted(random.uniform(0, 2 * math.pi) for _ in range(16))
rads = [0, 45, 120, 230, 380, 700]
SHARDS = []
for i in range(len(angs)):
    a0, a1 = angs[i], angs[(i + 1) % len(angs)] + (2 * math.pi if i == len(angs) - 1 else 0)
    for j in range(len(rads) - 1):
        r0, r1 = rads[j] * random.uniform(.85, 1.15), rads[j + 1] * random.uniform(.85, 1.15)
        pts = [(IMP[0] + r * math.cos(a), IMP[1] + r * math.sin(a)) for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
        poly = [(min(max(x, 0), PW), min(max(y, 0), POS.height)) for x, y in pts]
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        bb = (int(min(xs)), int(min(ys)), int(math.ceil(max(xs))), int(math.ceil(max(ys))))
        if bb[2] - bb[0] < 4 or bb[3] - bb[1] < 4: continue
        m = Image.new("L", POS.size); ImageDraw.Draw(m).polygon(poly, fill=255)
        piece = POS.copy(); piece.putalpha(Image.composite(POS.getchannel("A"), Image.new("L", POS.size), m)); piece = piece.crop(bb)
        ed = Image.new("RGBA", piece.size); ImageDraw.Draw(ed).polygon([(x - bb[0], y - bb[1]) for x, y in poly], outline=(255, 255, 255, 200), width=2); piece.alpha_composite(ed)
        cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2; dx, dy = cx - IMP[0], cy - IMP[1]; n = math.hypot(dx, dy) or 1
        sp = random.uniform(380, 820) * (1.2 - min(1, n / 600) * .5)
        SHARDS.append(dict(img=piece, c=(cx, cy), v=(dx / n * sp, dy / n * sp - random.uniform(60, 220)), w=random.uniform(-260, 260), d=random.uniform(0, .08)))
CRACKS = [(a, random.uniform(.6, 1.0)) for a in angs] + [(random.uniform(0, 2 * math.pi), random.uniform(.2, .5)) for _ in range(10)]


IGBLUE = (0, 149, 246)
def verified(name, size=40, bgc=WHITE, fg=INK):
    """Nombre con la insignia azul de verificado, como en Instagram."""
    f = SANS(800, size); tw = int(f.getlength(name)); bs = int(size * 1.05); pad = int(size * .55); h = int(size * 1.75)
    c = Image.new("RGBA", (pad * 2 + tw + int(size * .3) + bs, h)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, c.width - 1, h - 1), h // 2, fill=bgc + (255,))
    d.text((pad, h / 2), name, font=f, fill=fg + (255,), anchor="lm")
    cx, cy, r = pad + tw + int(size * .3) + bs / 2, h / 2, bs / 2
    pts = [(cx + (r if k % 2 == 0 else r * .82) * math.cos(k * math.pi / 12), cy + (r if k % 2 == 0 else r * .82) * math.sin(k * math.pi / 12)) for k in range(24)]
    d.polygon(pts, fill=IGBLUE + (255,))
    d.line((cx - r * .42, cy + r * .02, cx - r * .1, cy + r * .34, cx + r * .45, cy - r * .3), fill=WHITE + (255,), width=max(3, int(size * .13)), joint="curve")
    return shadow(c, 8, 8, .3)

def bg(T):
    im = Image.new("RGBA", (W, H), PUR + (255,)); stripes(im, T, 0, WHITE); ring(im, 360, 640, 330, T * 1.5, LILL, .35); ring(im, 360, 640, 280, -T * 1.6, WHITE, .3, 3, 24); return im

def mirror(T):
    """Póster como espejo: marco blanco y un brillo que lo cruza."""
    m = POS.copy(); t = (T * .9) % 2.2
    sh = Image.new("RGBA", m.size); d = ImageDraw.Draw(sh); x = lerp(-300, PW + 300, t / 1.2)
    d.polygon([(x, 0), (x + 80, 0), (x - 260, m.height), (x - 340, m.height)], fill=(255, 255, 255, 70)); m.alpha_composite(sh)
    if T >= T_CRACK:                                   # grietas que crecen desde el golpe
        p = eo(prog(T, T_CRACK, T_BREAK)); d = ImageDraw.Draw(m)
        for a, k in CRACKS:
            r = 700 * k * p; segs = 6; px_, py_ = IMP
            for s in range(1, segs + 1):
                rr = r * s / segs; jit = math.sin(a * 13 + s * 2.1) * 6
                nx, ny = IMP[0] + rr * math.cos(a) + jit, IMP[1] + rr * math.sin(a) - jit
                d.line((px_, py_, nx, ny), fill=(255, 255, 255, 235), width=3 if s < 3 else 2); px_, py_ = nx, ny
        for r in (35, 90):
            if p > r / 120: d.ellipse((IMP[0] - r, IMP[1] - r * .9, IMP[0] + r, IMP[1] + r * .9), outline=(255, 255, 255, 160), width=2)
    fr = Image.new("RGBA", (PW + 16, m.height + 16), WHITE + (255,)); fr.alpha_composite(m, (8, 8)); return shadow(fr, 10, 10, .35)

def frame(T):
    im = bg(T); paste(im, XE, 360, 175, clamp01(T * 3))
    shake = (math.sin(T * 90) * 8 * (1 - prog(T, T_CRACK, T_BREAK + .25))) if T_CRACK <= T < T_BREAK + .25 else 0
    if T < T_BREAK:
        paste(im, mirror(T), 360 + shake, 640, 1.0)
    else:
        t = T - T_BREAK
        for s in SHARDS:                               # los pedazos salen volando con giro y gravedad
            tt = max(0, t - s["d"]); x = PX + 8 + s["c"][0] + s["v"][0] * tt; y = PY + 8 + s["c"][1] + s["v"][1] * tt + 900 * tt * tt
            a = clamp01(1 - tt / 1.1)
            if a <= 0: continue
            sc = 1 + .35 * tt; pc = s["img"].resize((max(1, int(s["img"].width * sc)), max(1, int(s["img"].height * sc)))).rotate(s["w"] * tt, expand=True, resample=Image.BICUBIC)
            paste(im, pc, x, y, a)
        # la jugadora sale del espejo hacia la cámara
        p = prog(T, T_BREAK, T_BREAK + .55); e = ease_back(p, 1.3)
        sc = lerp(.42, 1.0, e); g = GIRL.resize((int(GIRL.width * 1.25 * sc), int(GIRL.height * 1.25 * sc)), Image.LANCZOS)
        gx, gy = lerp(PX + 8 + IMP[0], 360, eo(p)), lerp(PY + 8 + IMP[1] + 60, 760, eo(p))
        if p < 1:
            for k in range(1, 4): paste(im, g, gx - (gx - 360) * k * .06, gy + k * 18, .18 * (1 - p))   # estela
        tc = T_BREAK + 1.5
        if T < tc:
            paste(im, shadow(g, 10, 10, .3), gx, gy, clamp01(p * 3))
            if T > T_BREAK + .6: paste(im, verified("jugadora", 40), 360, 1010, clamp01((T - T_BREAK - .6) * 4))
        else:                                          # entra su clip y ella queda al lado
            q = eo(prog(T, tc, tc + .4)); g2 = g.resize((int(g.width * lerp(1, .55, q)), int(g.height * lerp(1, .55, q))))
            c = L.rcard(Image.fromarray(CLIP[int((T - tc) * 30) % len(CLIP)]).convert("RGBA"), 18, WHITE); c._clip = True
            paste(im, c, 360, lerp(900, 520, q), clamp01(q * 2))
            paste(im, shadow(g2, 8, 8, .3), lerp(360, 200, q), lerp(760, 905, q), 1)
            paste(im, verified("jugadora", 32), 480, 905, clamp01(q * 2))
    tb = T - T_BREAK
    if 0 <= tb < .12: im = Image.blend(im, canvas(WHITE + (255,)), .8 * (1 - tb / .12))
    particles(im, T, WHITE, .3)
    paste(im, text_layer("@DuplexDragon_", SANS(600, 18), WHITE), 40, 128, .7, "lm")
    return im.convert("RGB")

raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "12", "-t", "3", "-i", os.path.join(HERE, "..", "hush", "clips", "of.mp4"), "-vf",
                      "fps=30,crop=720:405:0:497,scale=680:382", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout   # cuadro 16:9 COMPLETO: arma, kill feed y habilidades
CLIP = np.frombuffer(raw, np.uint8).reshape(-1, 382, 680, 3)

if __name__ == "__main__":
    out = sys.argv[1]
    if "--preview" in sys.argv:
        ts = [.3, .9, 1.1, 1.2, 1.35, 1.6, 2.0, 2.8, 3.4, 4.0]; ims = [frame(t).resize((W // 3, H // 3)) for t in ts]
        sh = Image.new("RGB", (W // 3 * 5, H // 3 * 2))
        for k, x in enumerate(ims): sh.paste(x, ((k % 5) * W // 3, (k // 5) * H // 3))
        sh.save(out); sys.exit()
    A = os.path.join(HERE, "..", "audio") + "/"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", A + "glitch.48.wav", "-i", A + "impact.48.wav", "-i", A + "whoosh.48.wav", "-i", A + "pop.48.wav", "-filter_complex",
                          f"[1:a]adelay={int(T_CRACK*1000)}|{int(T_CRACK*1000)},volume=0.5[a];[2:a]adelay={int(T_BREAK*1000)}|{int(T_BREAK*1000)}[b];"
                          f"[3:a]adelay={int((T_BREAK+.05)*1000)}|{int((T_BREAK+.05)*1000)}[c];[4:a]adelay={int((T_BREAK+1.5)*1000)}|{int((T_BREAK+1.5)*1000)}[d];"
                          f"[a][b][c][d]amix=inputs=4:normalize=0,apad=whole_dur={DUR}[o]", "-map", "0:v", "-map", "[o]", "-t", str(DUR),
                          "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait(); print("OK", out)
