#!/usr/bin/env python3
"""Publicidad GameBros (Suba): video 4K a 120 fps del vendedor + motion graphics morados cada vez que dice "FC 27".
Estilo de las referencias de CapCut: subtítulos palabra por palabra, texto detrás de la persona, pantallas de un color y match cut."""
import os, sys, math, json, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render_smg as S
from render_smg import (W, H, PUR, LIL, LILL, WHITE, INK, ANTON, IT, SANS, bg, shadow, clamp01, text_layer, paste, prog, eo, lerp, canvas,
                        ease_back, slam, ribbon, ring, stripes, particles, brackets, stamp, pop)
import render_loud as L
import render_sen as SN
HERE = os.path.dirname(os.path.abspath(__file__)); PD = os.path.join(HERE, "..", "gamebros"); FPS = 30
PROXY = os.path.join(PD, "raw", "proxy1080.mp4"); FW, FH = 1080, 1920
SONG = os.path.join(HERE, "..", "audio", "musica", "c9_tiktok.mp3")
VEND = 29.45; DUR = VEND + 4.5

# --- palabras con su tiempo (transcripción con Gemini; "FC 27" confirmado escuchando el audio) ---
TR = [("Papi,", 0.0), ("llegó", .3), ("diciembre.", .6), ("Y", 1.9), ("si", 2.1), ("usted", 2.3), ("no", 2.5), ("tiene", 2.7), ("el", 3.0), ("FC 27", 3.1),
      ("para", 4.1), ("su", 4.4), ("Play 5,", 4.5), ("para", 4.9), ("su", 5.1), ("Xbox,", 5.2), ("yo", 5.6), ("no", 5.7), ("sé", 5.8), ("qué", 5.9), ("espera.", 6.1),
      ("Pero", 6.6), ("también", 6.8), ("vea", 7.1), ("lo", 7.3), ("que", 7.4), ("tenemos", 7.5), ("acá:", 7.9), ("esos", 8.3), ("soportes", 8.5), ("de", 8.9),
      ("controles", 9.0), ("de", 9.4), ("Messi,", 9.5), ("de", 9.9), ("Cristiano", 10.0), ("Ronaldo.", 10.4), ("También", 11.0), ("puede", 11.4), ("conseguir", 11.7),
      ("acá", 12.2), ("su", 12.4), ("consola", 12.6), ("a", 13.0), ("un", 13.1), ("precio", 13.3), ("increíble", 13.6), ("pa'", 14.2), ("que", 14.3), ("juegue", 14.5),
      ("un", 14.8), ("torneo", 14.9), ("con", 15.3), ("sus", 15.5), ("amigos.", 15.6), ("Soportes", 16.4), ("de", 16.7), ("control", 16.8), ("de", 17.2), ("FC 27,", 17.4),
      ("lo", 18.1), ("que", 18.2), ("usted", 18.4), ("necesite", 18.7), ("acá", 19.1), ("se", 19.3), ("le", 19.4), ("tiene", 19.6), ("en", 19.9), ("GameBros.", 20.1),
      ("Entonces", 21.1), ("no", 21.5), ("deje", 21.7), ("pasar", 21.9), ("esto,", 22.2), ("no", 22.8), ("deje", 22.9), ("pasar.", 23.2), ("No", 24.3), ("pierda", 24.4),
      ("diciembre", 24.7), ("sin", 25.1), ("jugar", 25.3), ("el", 25.6), ("FC 27,", 25.7), ("que", 26.7), ("está", 26.9), ("siendo", 27.2), ("un", 27.6), ("juegazo.", 27.8)]
KEY = {"diciembre", "fc 27", "play 5", "xbox", "messi", "cristiano", "ronaldo", "consola", "increíble", "torneo", "amigos", "soportes", "gamebros", "juegazo", "pasar", "espera"}
def clean(w): return w.strip(".,:;¡!¿?").lower()

# --- clips de FC 27 (sin textos, sin marcas, sin HUD: recortados) ---
FC = os.path.join(PD, "fc"); _GC = {}
CROP = {"fc1": (0, 300, 576, 520), "fc2": (0, 265, 576, 430)}
def gclip(name, ss, t, size, dur=3.0):
    key = (name, ss, size)
    if key not in _GC:
        x, y, w, h = CROP[name]
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(dur), "-i", os.path.join(FC, name + ".mp4"), "-vf",
                              f"fps=30,crop={w}:{h}:{x}:{y},scale={size[0]}:{size[1]}:force_original_aspect_ratio=increase:flags=lanczos,crop={size[0]}:{size[1]},eq=contrast=1.06:saturation=1.12",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        _GC[key] = np.frombuffer(raw, np.uint8).reshape(-1, size[1], size[0], 3)
    fr = _GC[key]; return Image.fromarray(fr[int(t * 30) % len(fr)]).convert("RGBA")
def clipcard(im, name, ss, T, t0, size, y):
    p = ease_back(prog(T, t0, t0 + .28), 1.3)
    if p <= 0: return
    c = L.rcard(gclip(name, ss, T - t0, size), 28, WHITE); s_ = lerp(.86, 1, p) * (1 + .02 * max(0, T - t0))
    c = c.resize((int(c.width * s_), int(c.height * s_))); paste(im, c, 360, y, clamp01(p * 2))

# --- escenas de motion graphics (lienzo 720×1280) ---
CUTS = [(3.0, 4.45, "fc27a"), (4.45, 4.95, "play"), (4.95, 5.55, "xbox"), (14.75, 16.3, "torneo"), (17.25, 18.1, "fc27b"), (25.55, 26.65, "fc27c"), (VEND, DUR, "cierre")]
LOGO = L.rcard(Image.open(os.path.join(PD, "logo_gamebros.jpg")).convert("RGBA").resize((320, 320), Image.LANCZOS), 32, WHITE)
def pur():
    im = Image.new("RGBA", (W, H), PUR + (255,)); return im
def big(im, txt, T, t0, col, y, size=210):
    f = IT(900, size)
    while f.getlength(txt) > 600: f = IT(900, f.size - 6)
    slam(im, txt, f, 360, y, T, t0, col)
def kick(im, txt, T, t0, col, y, size=30):
    """Etiqueta chica en sans espaciada (como 'chapter 8' de las referencias)."""
    if T < t0: return
    lay = text_layer("  ".join(txt.upper()) if len(txt) < 14 else txt.upper(), SANS(700, size), col)
    if col == WHITE:
        o = Image.new("RGBA", (lay.width + 16, lay.height + 16)); sh = Image.new("RGBA", lay.size, (30, 0, 60, 255)); sh.putalpha(lay.getchannel("A").filter(ImageFilter.GaussianBlur(4)))
        o.alpha_composite(sh, (8, 10)); o.alpha_composite(lay, (8, 8)); lay = o
    paste(im, lay, 360, y, clamp01((T - t0) * 6))
def tint(img, col):
    o = Image.new("RGBA", img.size, col + (255,)); o.putalpha(img.getchannel("A")); return o
PS = tint(Image.open(os.path.join(PD, "logo_ps.png")).convert("RGBA"), PUR); XB = tint(Image.open(os.path.join(PD, "logo_xbox.png")).convert("RGBA"), WHITE)
def logo_in(im, lg, w, y, T, t0):
    p = ease_back(prog(T, t0, t0 + .25), 1.6)
    if p > 0: l = lg.resize((max(1, int(w * p)), max(1, int(lg.height * w / lg.width * p))), Image.LANCZOS); paste(im, l, 360, y, clamp01(p * 2))
def cut_scene(kind, T, t0):
    if kind == "fc27a":
        im = pur(); stripes(im, T, t0, WHITE); ring(im, 360, 720, 320, T * 1.5, LILL, .35)
        kick(im, "el nuevo", T, t0, WHITE, 175); big(im, "FC 27", T, t0 + .02, WHITE, 300); clipcard(im, "fc1", 7.6, T, t0 + .12, (600, 560), 790)
    elif kind == "play":
        im = bg("w", ""); logo_in(im, PS, 300, 540, T, t0); big(im, "Play 5", T, t0 + .05, PUR, 800, 150)
    elif kind == "xbox":
        im = pur(); logo_in(im, XB, 260, 540, T, t0); big(im, "Xbox", T, t0 + .05, WHITE, 800, 160)
    elif kind == "torneo":
        im = pur(); stripes(im, T, t0, WHITE); ring(im, 360, 720, 320, T * 1.5, LILL, .35)
        kick(im, "un torneo con", T, t0, WHITE, 175); big(im, "tus amigos", T, t0 + .1, WHITE, 290, 130); clipcard(im, "fc2", 19.0, T, t0 + .15, (620, 462), 740)
    elif kind == "fc27b":
        im = bg("w", ""); stripes(im, T, t0, PUR, .5)
        kick(im, "soportes de control", T, t0, PUR, 150); big(im, "FC 27", T, t0, PUR, 260); clipcard(im, "fc1", 16.0, T, t0 + .08, (600, 560), 720)
    elif kind == "fc27c":
        im = pur(); stripes(im, T, t0, WHITE); ring(im, 360, 720, 320, T * 1.5, LILL, .35)
        kick(im, "no te quedes sin", T, t0, WHITE, 150); big(im, "FC 27", T, t0, WHITE, 260); clipcard(im, "fc2", 28.5, T, t0 + .08, (620, 462), 720)
    else:                                                           # cierre de la tienda: logo + las dos sedes
        im = pur(); stripes(im, T, t0, WHITE); ring(im, 360, 380, 280, T * 1.4, LILL, .35); ring(im, 360, 380, 230, -T * 1.6, WHITE, .3, 3, 24)
        pl = ease_back(prog(T, t0, t0 + .4), 1.3)
        if pl > 0: lg = LOGO.resize((int(LOGO.width * lerp(.8, 1, pl)), int(LOGO.height * lerp(.8, 1, pl)))); paste(im, lg, 360, 370 + 6 * math.sin(T * 2), clamp01(pl * 2))
        if T > t0 + .5: ribbon(im, "2 SEDES EN SUBA", 360, 600, T, t0 + .5, WHITE, PUR, 50, "mm")
        if T > t0 + .9: pop(im, SN.namechip("TRANSVERSAL 92 BIS #129C-27 · 2.º PISO", WHITE, PUR, 26), 360, 680, T, t0 + .9, .3)
        if T > t0 + 1.2: pop(im, SN.namechip("TRANSVERSAL 92 BIS #129C-20", WHITE, PUR, 26), 360, 735, T, t0 + 1.2, .3)
        if T > t0 + 1.35:
            ig = SN.namechip("@GAMEBROSOFICIAL12S", PUR, WHITE, 30); c = Image.new("RGBA", (ig.width + 56, ig.height)); c.alpha_composite(ig, (56, 0))
            d = ImageDraw.Draw(c); r0 = (4, ig.height / 2 - 22, 48, ig.height / 2 + 22); d.rounded_rectangle(r0, 12, outline=WHITE + (255,), width=4)
            d.ellipse((15, ig.height / 2 - 11, 37, ig.height / 2 + 11), outline=WHITE + (255,), width=4); d.ellipse((38, ig.height / 2 - 17, 43, ig.height / 2 - 12), fill=WHITE + (255,))
            pop(im, c, 360, 800, T, t0 + 1.35, .3)
        if T > t0 + 1.5: pop(im, SN.namechip("CONSOLAS · JUEGOS · ACCESORIOS", INK, WHITE, 26), 360, 870, T, t0 + 1.5, .3)
        if T > t0 + 1.9: stamp(im, "¡VISÍTANOS!", 360, 975, T, t0 + 1.9, (255, 255, 255), -5, 90)
        particles(im, T, WHITE, .4)
    tt = T - t0
    if tt < .1: im = Image.blend(im, canvas(LILL + (255,)), .7 * (1 - tt / .1))     # flash en cada corte
    return im

# --- capa sobre el video (lienzo 720×1280 transparente) ---
def caption(ov, T):
    cur = [(w, t) for w, t in TR if t <= T][-1:] if T < VEND else []
    if not cur: return
    w, t = cur[0]; nxt = [t2 for _, t2 in TR if t2 > t]; end = min(nxt[0] if nxt else t + .6, t + .7)
    if T > end + .05: return
    p = eo(clamp01((T - t) / .12)); k = clean(w) in KEY
    lay = text_layer(w.strip(".,:"), IT(900, 92) if k else SANS(800, 50), WHITE)
    o = Image.new("RGBA", (lay.width + 16, lay.height + 16)); sh = Image.new("RGBA", lay.size, (20, 0, 40, 255)); sh.putalpha(lay.getchannel("A").filter(ImageFilter.GaussianBlur(4)))
    o.alpha_composite(sh, (8, 12)); o.alpha_composite(lay, (8, 8)); s_ = lerp(1.25, 1, p)
    o = o.resize((max(1, int(o.width * s_)), max(1, int(o.height * s_)))); paste(ov, o, 360, 760, p)
def label2(ov, small, bigw, T, t0, y=1010):
    if T < t0: return
    p = eo(clamp01((T - t0) / .2)); kick(ov, small, T, t0, WHITE, y - 62, 26)
    lay = text_layer(bigw, IT(900, 96), WHITE); o = Image.new("RGBA", (lay.width + 20, lay.height + 20)); sh = Image.new("RGBA", lay.size, (40, 0, 70, 255))
    sh.putalpha(lay.getchannel("A").filter(ImageFilter.GaussianBlur(6))); o.alpha_composite(sh, (10, 14)); o.alpha_composite(lay, (10, 10))
    o = o.resize((max(1, int(o.width * lerp(1.2, 1, p))), max(1, int(o.height * lerp(1.2, 1, p))))); paste(ov, o, 360, y, p)
def overlay(T):
    ov = canvas()
    if 8.4 < T < 11.0: pop(ov, SN.namechip("SOPORTES DE CONTROL", PUR, WHITE, 34), 360, 960, T, 8.4, .3)
    if 9.4 < T < 11.0: pop(ov, SN.namechip("MESSI · CRISTIANO RONALDO", WHITE, PUR, 28), 360, 1020, T, 9.45, .3)
    if 12.5 < T < 13.25: pop(ov, SN.namechip("TU CONSOLA", PUR, WHITE, 36), 360, 1000, T, 12.55, .3)
    if 13.25 < T < 14.75: label2(ov, "precio", "increíble", T, 13.3)
    if 16.3 < T < 17.25: pop(ov, SN.namechip("SOPORTES DE CONTROL", PUR, WHITE, 34), 360, 1000, T, 16.35, .3)
    if 21.0 < T < 24.2: label2(ov, "no lo dejes", "pasar", T, 21.1)
    if 27.6 < T < VEND: label2(ov, "está siendo un", "juegazo", T, 27.7)
    if not (13.25 < T < 14.75 or 21.0 < T < 24.2 or 27.6 < T < VEND or any(a <= T < b for a, b, _ in BEHIND)): caption(ov, T)
    return ov

# --- texto detrás de la persona (recorte con IA de los cuadros del inicio y de "GameBros") ---
BEHIND = [(0.25, 1.95, "diciembre"), (19.95, 21.0, "GameBros")]
MK = os.path.join(PD, "masks2")
def behind(frame, T):
    for a, b, txt in BEHIND:
        if a <= T < b:
            i = int(T * 30); mp = os.path.join(MK, f"m{i:04d}.png")
            if not os.path.exists(mp):                                  # máscaras cada 3 cuadros: se usa la más cercana
                cand = [j for j in range(i - 3, i + 4) if os.path.exists(os.path.join(MK, f"m{j:04d}.png"))]
                if not cand: return frame
                mp = os.path.join(MK, f"m{min(cand, key=lambda j: abs(j - i)):04d}.png")
            m = Image.open(mp).convert("L").resize((FW, FH), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2))
            p = eo(clamp01((T - a) / .25)); f = IT(900, 330)
            while f.getlength(txt) > 1020: f = IT(900, f.size - 4)
            lay = Image.new("RGBA", (FW, FH)); d = ImageDraw.Draw(lay)
            d.text((FW / 2, lerp(520, 400, p)), txt, font=f, fill=WHITE + (int(255 * p),), anchor="mm")
            out = frame.copy(); out.alpha_composite(lay); person = frame.copy(); person.putalpha(m); out.alpha_composite(person); return out
    return frame

sys.path.insert(0, "/home/user/finanzas/motion_graphics/color"); import igualar as IG
COL = json.load(open(os.path.join(PD, "color.json"))); CUR_T = [0.0]
_VIG = None
def grade(img):
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[:FH, :FW]; _VIG = (1 - .22 * (((xx - FW / 2) / (FW / 2)) ** 2 + ((yy - FH / 2) / (FH / 2)) ** 2) / 2)[..., None].astype(np.float32)
    o_ = np.asarray(img.convert("RGB"))
    a = IG.blancos(IG.piel_original(IG.vivo(IG.aplicar(o_, COL["match"]), vib=.85, contraste=1.08, led=.55), o_), o_).astype(np.float32) / 255     # shot match + look gamer vivo + calificador de piel
    gi = COL["ganancias"]; x = CUR_T[0] * COL["fps_muestras"]; i0 = int(min(max(x, 0), len(gi) - 1)); i1 = min(i0 + 1, len(gi) - 1); fr_ = min(max(x - i0, 0), 1)
    a = a * (np.array(gi[i0], np.float32) * (1 - fr_) + np.array(gi[i1], np.float32) * fr_)                       # uniformidad cuadro a cuadro
    return Image.fromarray((np.clip(a * _VIG, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
class Reader:
    def __init__(s, start=0.0):
        s.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(start), "-i", PROXY, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); s.last = None
    def next(s):
        b = s.p.stdout.read(FW * FH * 3)
        if len(b) == FW * FH * 3: s.last = Image.fromarray(np.frombuffer(b, np.uint8).reshape(FH, FW, 3)).convert("RGBA")
        return s.last
HITS = [3.0, 4.45, 4.95, 9.5, 10.0, 13.3, 14.75, 17.25, 20.1, 21.1, 25.55, 27.7, VEND]
def punch(img, T):
    """Pequeño zoom de golpe en las palabras fuertes (como las referencias)."""
    d = min([T - h for h in HITS if 0 <= T - h < .35] or [9]);
    if d > .35: return img
    s_ = 1 + .06 * (1 - eo(d / .35)); w, h = int(FW / s_), int(FH / s_)
    return img.crop(((FW - w) // 2, (FH - h) // 2, (FW - w) // 2 + w, (FH - h) // 2 + h)).resize((FW, FH), Image.BICUBIC)
def frame(T, foot):
    for a, b, kind in CUTS:
        if a <= T < b: return cut_scene(kind, T, a).resize((FW, FH), Image.LANCZOS).convert("RGB")
    CUR_T[0] = T; img = behind(foot, T); img = punch(img, T)            # color original, sin gradación (lo pidió Carlos)
    img.alpha_composite(overlay(T).resize((FW, FH), Image.LANCZOS))
    if T < .08: img = Image.blend(img, Image.new("RGBA", (FW, FH), WHITE + (255,)), .6 * (1 - T / .08))
    return img.convert("RGB")

def audio(out):
    vo = os.path.join(PD, "voz.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", PROXY, "-vn", "-af", f"highpass=f=80,afftdn=nf=-25,loudnorm=I=-14:TP=-1.5:LRA=9,apad=whole_dur={DUR},atrim=0:{DUR}", "-ar", "48000", "-ac", "2", vo], check=True)
    A = os.path.join(HERE, "..", "audio") + "/"; SR = 48000; Ns = int(DUR * SR); fx = np.zeros((Ns, 2), np.float32)
    def rd(p):
        w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
    ev = [("swoosh", a - .15, .5) for a, b, k in CUTS] + [("hit808", h, .45) for h in HITS] + [("pop", 8.45, .5), ("pop", 9.5, .5), ("impact", 13.3, .5), ("boom", VEND, .5), ("shimmer", VEND + .5, .5), ("pop", VEND + .9, .5), ("pop", VEND + 1.2, .5), ("impact", VEND + 1.9, .5)]
    for k_, t0, g in ev:
        s = rd(A + k_ + ".48.wav"); j = max(0, int(t0 * SR)); n = min(len(s), Ns - j)
        if n > 0: fx[j:j + n] += s[:n] * g
    sf = os.path.join(PD, "sfx.wav"); w = wave.open(sf, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(fx * .5, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vo, "-i", SONG, "-i", sf, "-filter_complex",
                    f"[0:a]asplit=2[vx][key];[1:a]atrim=start=29.3,asetpts=PTS-STARTPTS,aresample=48000,volume=0.30[m];[m][key]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=300[md];"
                    f"[vx][md][2:a]amix=inputs=3:normalize=0:duration=first,atrim=0:{DUR},afade=t=out:st={DUR - 1.2}:d=1.2,alimiter=limit=0.95[a]", "-map", "[a]", "-ar", "48000", out], check=True)

if __name__ == "__main__":
    a = sys.argv[1:]
    if "--preview" in a:
        ts = [float(x) for x in a[a.index("--preview") + 1].split(",")]; ims = []
        for T in ts:
            r = Reader(min(T, VEND - .05)); f = r.next(); r.p.kill(); ims.append(frame(T, f).resize((W // 2, H // 2)))
        sh = Image.new("RGB", (W // 2 * min(6, len(ims)), H // 2 * ((len(ims) + 5) // 6)))
        for k, x in enumerate(ims): sh.paste(x, ((k % 6) * W // 2, (k // 6) * H // 2))
        sh.save(os.path.join(HERE, "preview.jpg"), quality=85); print("preview ok", DUR); sys.exit()
    out = a[0]; mix = os.path.join(PD, "mezcla.wav"); audio(mix)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{FW}x{FH}", "-r", str(FPS), "-i", "-", "-i", mix, "-map", "0:v", "-map", "1:a",
                          "-c:a", "aac", "-b:a", "256k", "-t", str(DUR), "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    r = Reader(0); last = None
    for k in range(int(DUR * FPS)):
        T = k / FPS; f = r.next() if T < VEND else last; last = f
        p.stdin.write(frame(T, f).tobytes())
    p.stdin.close(); p.wait(); print("OK", out, DUR)
