#!/usr/bin/env python3
"""PLANTILLA GENÉRICA DE NOTICIA (estilo @DuplexDragon_): Valorant, FC 27 o GTA VI, sin código nuevo.

Todo sale de un archivo noticia.json dentro de la carpeta del proyecto:
  proyecto/
    noticia.json      → guion + escenas (ver ejemplo_noticia/noticia.json)
    guion.json        → lo crea este script a partir de noticia.json (lo lee gen_voz.py)
    voz/lXX.wav/json  → voz de ElevenLabs con tiempos (python3 gen_voz.py proyecto)
    fotos/ logos/ clips/  → material de Carlos

Uso:
  python3 _plantilla_noticia.py proyecto --guion          # escribe guion.json (después: python3 gen_voz.py proyecto)
  python3 _plantilla_noticia.py proyecto --preview        # hoja de ~48 cuadros: proyecto/preview.jpg
  python3 _plantilla_noticia.py proyecto salida.mp4       # render final 1080x1920
  NOTICIA=proyecto python3 revisor_texto.py _plantilla_noticia 4   # revisor de texto (CHOQUES: 0)

Tipos de escena (una por frase del guion, en el mismo orden):
  gancho     {"titulo", "chip", "logo" | "foto"}                         → el tema primero, con pop y flash
  titulo     {"chip", "titulo", "imagen"?, "clip"?, "notas": [...]}      → explicación con chips que entran en la palabra
  logos      {"chip", "titulo", "logos": [{"archivo","nombre","en"}], "destacado": i, "vs": bool}
  fecha      {"chip", "titulo", "dia", "mes", "semana", "notas": [...]}
  cta        {"linea1", "linea2", "fuentes": [..]}                       → comenta, comparte y + SEGUIR
Notas: {"texto", "en": "palabra exacta de la voz", "ok": true|false|null}
Clip:  {"archivo", "recorte": [x,y,w,h] (solo la zona de juego), "desde", "hasta", "momento", "en": "palabra"}
       El clip se ve COMPLETO (16:9 a 680 px) y el "momento" cae justo en la palabra "en".
"""
import os, sys, math, wave, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import motor_base as S                                   # motor liviano: no carga material de otros videos
from motor_base import (W, H, PUR, LIL, LILL, WHITE, INK, ANTON, IT, SANS, bg, shadow, clamp01, text_layer, paste, prog, eo, lerp, canvas,
                        scale_about, word, pop, ease_back, slam, ring, stripes, particles, brackets, U, counter)
L = SN = S
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30

# ---------- proyecto ----------
_args = [a for a in sys.argv[1:] if not a.startswith("--")]
PD = os.path.abspath(os.environ.get("NOTICIA") or (_args[0] if _args else os.path.join(HERE, "..", "ejemplo_noticia")))
CFG = json.load(open(os.path.join(PD, "noticia.json")))
ESC = CFG["escenas"]
if "--guion" in sys.argv:
    json.dump([e["voz"] for e in ESC], open(os.path.join(PD, "guion.json"), "w"), ensure_ascii=False, indent=1)
    print("guion.json listo: ahora python3 gen_voz.py", PD); sys.exit()
ACC = {"valorant": WHITE, "fc27": (46, 158, 79), "gta": (255, 79, 163)}.get(CFG.get("nicho", "valorant"), WHITE)
SONG = os.path.join(HERE, "..", "audio", "musica", CFG.get("musica", "c9_ext84.wav"))   # si no está, el video va sin música de fondo
def P(rel): return rel if os.path.isabs(rel) else os.path.join(PD, rel)

N = len(ESC); DL, WT = [], []
for i in range(N):                                     # si solo está el mp3 de ElevenLabs (como en el repo), se arma el wav acelerado 1,1×
    wv, mp = os.path.join(PD, "voz", f"l{i:02d}.wav"), os.path.join(PD, "voz", f"l{i:02d}.mp3")
    if not os.path.exists(wv) and os.path.exists(mp):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp, "-af", "atempo=1.1", "-ar", "48000", "-ac", "2", wv], check=True)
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
def _clean(w): return w.strip(".,:;¿?¡!…\"'()").lower()
def wx(k, w_, n=0):
    """Tiempo de la palabra EXACTA w_ (la n-ésima) en la frase k; si no está, busca por pedazo; si tampoco, el inicio de la frase."""
    if w_ is None: return LS[k]
    hits = [st for w, st in WT[k] if _clean(w) == _clean(w_)] or [st for w, st in WT[k] if _clean(w_) in _clean(w)]
    return LS[k] + (hits[min(n, len(hits) - 1)] if hits else 0.0)

# ---------- piezas ----------
MAXW = 580
def fit(txt, size, maxw=MAXW):
    f = ANTON(size)
    while f.getlength(txt) > maxw and size > 20: size -= 2; f = ANTON(size)
    return f
def chip(txt, col, fg, size=28): return SN.namechip(txt, col, fg, size)
def tick(ok, sz):
    c = Image.new("RGBA", (sz, sz)); d = ImageDraw.Draw(c); d.ellipse((0, 0, sz - 1, sz - 1), fill=((46, 158, 79) if ok else (220, 40, 80)) + (255,))
    if ok: d.line((sz * .25, sz * .52, sz * .43, sz * .7, sz * .76, sz * .32), fill=WHITE + (255,), width=max(4, sz // 8))
    else: d.line((sz * .3, sz * .3, sz * .7, sz * .7), fill=WHITE + (255,), width=max(4, sz // 8)); d.line((sz * .3, sz * .7, sz * .7, sz * .3), fill=WHITE + (255,), width=max(4, sz // 8))
    return shadow(c, 5, 5, .3)
def note(im, T, t0, txt, ok, pb, y):
    c = chip(txt, WHITE if pb else PUR, PUR if pb else WHITE, 28)
    if ok is not None:
        tk = tick(ok, c.height - 6); cc = Image.new("RGBA", (c.width + tk.width + 12, max(c.height, tk.height)))
        cc.alpha_composite(tk, (0, (cc.height - tk.height) // 2)); cc.alpha_composite(c, (tk.width + 12, (cc.height - c.height) // 2)); c = cc
    pop(im, c, 360, y, T, t0 - .05, .3)
_LG = {}
def logo(path, sz, pb):
    """Cualquier logo (png con transparencia o jpg con fondo liso) → disco blanco con símbolo morado sobre morado, y al revés sobre blanco."""
    sz = max(4, int(sz)); key = (path, sz, pb)
    if key not in _LG:
        im = Image.open(P(path)).convert("RGBA"); a = np.asarray(im).astype(float)
        if a[..., 3].min() < 250: m = a[..., 3] / 255 * (a[..., :3].mean(2) > 8)
        else:
            rgb = a[..., :3]; border = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]]).mean(0)
            dist = np.sqrt(((rgb - border) ** 2).sum(2)); m = np.clip((dist - 40) / 50, 0, 1)
        mk = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)); bb = mk.point(lambda v: 255 if v > 60 else 0).getbbox()
        if bb: mk = mk.crop(bb)
        s = 118 / max(mk.size); mk = mk.resize((max(1, int(mk.width * s)), max(1, int(mk.height * s))), Image.LANCZOS)
        c = Image.new("L", (164, 164)); c.paste(mk, ((164 - mk.width) // 2, (164 - mk.height) // 2))
        disc, sym = (WHITE, PUR) if pb else (PUR, WHITE)
        out = Image.new("RGBA", (164, 164)); ImageDraw.Draw(out).ellipse((0, 0, 163, 163), fill=disc + (255,))
        sy = Image.new("RGBA", (164, 164), sym + (255,)); sy.putalpha(c); out.alpha_composite(sy)
        _LG[key] = shadow(out.resize((sz, sz), Image.LANCZOS), 6, 6, .3)
    return _LG[key]
_IM = {}
def imagen(path, maxw, maxh):
    """Foto o recorte (png con transparencia va suelto; foto normal va en tarjeta redondeada)."""
    key = (path, maxw, maxh)
    if key not in _IM:
        im = Image.open(P(path)).convert("RGBA"); im = im.crop(im.getchannel("A").getbbox() or (0, 0, im.width, im.height))
        s = min(maxw / im.width, maxh / im.height); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        if im.getchannel("A").getextrema()[0] < 250: im = S.fade_bottom(im, .12)
        else: im = L.rcard(im, 26, WHITE)
        _IM[key] = shadow(im, 10, 10, .3)
    return _IM[key]
_GC = {}
def clip(im, cfg, k, T, tcard, y):
    """Clip completo (sin recortar los lados): la jugada ("momento") cae justo en la palabra ("en"); antes y después se repite solo su ventana."""
    x0, y0, cw, ch = cfg["recorte"]; a, b = cfg["desde"], cfg["hasta"]; ww = 680; hh = int(ww * ch / cw) // 2 * 2
    if hh > 560: hh = 560; ww = int(hh * cw / ch) // 2 * 2
    key = (cfg["archivo"], a, b, tuple(cfg["recorte"]), ww)
    if key not in _GC:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", P(cfg["archivo"]), "-vf",
                              f"fps=30,crop={cw}:{ch}:{x0}:{y0},scale={ww}:{hh}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        _GC[key] = np.frombuffer(raw, np.uint8).reshape(-1, hh, ww, 3)
    fr = _GC[key]; n = len(fr); k0 = int((cfg.get("momento", a) - a) * 30); i = (k0 + int((T - wx(k, cfg.get("en"))) * 30)) % n
    pc = ease_back(prog(T, tcard, tcard + .3), 1.2)
    if pc <= 0: return
    c = L.rcard(Image.fromarray(fr[i]).convert("RGBA"), 18, WHITE); s_ = lerp(.85, 1, pc); c = c.resize((int(c.width * s_), int(c.height * s_))); c._clip = True
    paste(im, c, 360, y, clamp01(pc * 2))
def calcard(top, mes, dia, w=300, h=330):
    c = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=WHITE + (255,), outline=PUR + (255,), width=5)
    d.rounded_rectangle((0, 0, w - 1, 90), 28, fill=PUR + (255,)); d.rectangle((0, 60, w - 1, 90), fill=PUR + (255,))
    d.text((w / 2, 48), top, font=fit(top, 44, w - 40), fill=WHITE, anchor="mm")
    for x in (80, w - 80): d.rounded_rectangle((x - 10, -20, x + 10, 26), 8, fill=(60, 10, 90, 255))
    d.text((w / 2, 185), dia, font=ANTON(130), fill=PUR, anchor="mm"); d.text((w / 2, 288), mes, font=ANTON(48), fill=INK, anchor="mm")
    return shadow(c, 14, 12, .35)
def pur(T, name):
    im = Image.new("RGBA", (W, H), PUR + (255,)); stripes(im, T, SEG[name], WHITE); ring(im, 360, 640, 330, T * 1.5, LILL, .35); ring(im, 360, 640, 280, -T * 1.6, ACC, .35, 3, 24); return im
def white(T): im = bg("w"); ring(im, 360, 640, 300, T * 1.4, PUR if ACC == WHITE else ACC, .3, 3, 22); return im
def flash(im, T, ts):
    tt = T - max([x for x in ts if x <= T] or [-9])
    return Image.blend(im, canvas(LILL + (255,)), .75 * (1 - tt / .12)) if 0 < tt < .12 and T > .3 else im
def head(im, T, t0, e, fg, pb):
    if e.get("chip"): pop(im, chip(e["chip"], WHITE if pb else PUR, PUR if pb else WHITE, 30), 360, 205, T, t0 + .05, .3)
    if e.get("titulo"): slam(im, e["titulo"], fit(e["titulo"], 84), 360, 275, T, t0 + .1, fg)
def notes(im, T, k, e, pb, y0):
    for j, n in enumerate(e.get("notas", [])): note(im, T, wx(k, n.get("en")), n["texto"], n.get("ok"), pb, y0 + 65 * j)

def is_purple(k): return k % 2 == 0
def scene(name, T):
    k = int(name[1:]); e = ESC[k]; t0 = SEG[name]; pb = is_purple(k); fg = WHITE if pb else PUR
    im = pur(T, name) if pb else white(T); tipo = e["tipo"]
    if tipo == "gancho":
        slam(im, e["titulo"], fit(e["titulo"], 120), 360, 250, T, .05, fg)
        if e.get("logo"): pop(im, logo(e["logo"], 260, pb), 360, 620, T, .1, .35)
        elif e.get("foto"): pop(im, imagen(e["foto"], 520, 560), 360, 660, T, .1, .35)
        if e.get("chip"): pop(im, chip(e["chip"], WHITE if pb else PUR, PUR if pb else WHITE, 40), 360, 960, T, wx(k, e.get("chip_en")) - .05, .3)
    elif tipo == "titulo":
        head(im, T, t0, e, fg, pb); nn = len(e.get("notas", []))
        if e.get("clip") and os.path.exists(P(e["clip"]["archivo"])):      # si falta el clip, la escena sigue sin él
            clip(im, e["clip"], k, T, t0, 560); notes(im, T, k, e, pb, 880)
        elif e.get("imagen"):
            pop(im, imagen(e["imagen"], 520, 440 - 40 * max(0, nn - 2)), 360, 560 - 20 * max(0, nn - 2), T, t0 + .15, .35); notes(im, T, k, e, pb, 860 - 30 * max(0, nn - 2))
        else: notes(im, T, k, e, pb, 520)
    elif tipo == "logos":
        head(im, T, t0, e, fg, pb); lg = e["logos"]; dest = e.get("destacado", -1); n = len(lg)
        cols = 2 if n == 4 else min(n, 3); rows = math.ceil(n / cols)
        for j, it in enumerate(lg):
            r, c_ = divmod(j, cols); x = 360 + (c_ - (cols - 1) / 2) * (300 if cols == 2 else 210); y = 520 + r * 300 if rows > 1 else 600
            tt = wx(k, it.get("en")) - .05; p = ease_back(prog(T, tt, tt + .35), 1.5)
            if p <= 0: continue
            big = j == dest; paste(im, logo(it["archivo"], (190 if big else 160) * p, pb), x, y, clamp01(p * 2))
            if it.get("nombre"): paste(im, chip(it["nombre"], WHITE if pb else PUR, PUR if pb else WHITE, 30 if big else 24), x, y + 130, clamp01(p * 2))
            if e.get("vs") and j == 1 and n == 2: paste(im, text_layer("VS", ANTON(60), fg), 360, y, clamp01(p * 2))
    elif tipo == "fecha":
        head(im, T, t0, e, fg, pb); td = wx(k, e.get("en")) - .1; p = ease_back(prog(T, td, td + .35), 1.3)
        if p > 0: c = calcard(e.get("semana", ""), e["mes"], str(e["dia"])); paste(im, c.resize((max(1, int(c.width * p)), max(1, int(c.height * p)))), 360, 560, clamp01(p * 2))
        notes(im, T, k, e, pb, 830)
    elif tipo == "cta":
        return cta(T, k, e)
    return im

def cta(T, k, e):
    t0 = SEG[f"L{k}"]; t = T - t0; im = white(T)
    word(im, e.get("linea1", "¿Tú qué"), IT(400, 56), 360, 250, T, t0 + .1, INK); slam(im, e["linea2"], fit(e["linea2"], 120), 360, 355, T, t0 + .4, PUR)
    tc = wx(k, "comentarios") - .1; tsh = wx(k, "compártelo") - .15; tf = wx(k, "sígueme") - .1
    if T >= tf:
        b = Image.new("RGBA", (330, 96)); d = ImageDraw.Draw(b); d.rounded_rectangle((0, 0, 329, 95), 48, fill=PUR + (255,))
        d.text((165, 48), "+ SEGUIR", font=ANTON(52), fill=WHITE, anchor="mm"); b = shadow(b, 8, 8, .3)
        pop(im, b, 360, 560 + math.sin(T * 5) * 6, T, tf, .35); word(im, "@DuplexDragon_", IT(900, 40), 360, 665, T, tf + .1, PUR)
    elif T >= tc:
        ic, lb, t_ = (U.COMMENT, "comenta", tc) if T < tsh else (U.SHARE, "compártelo", tsh)
        pop(im, ic, 360, 560 + math.sin(T * 5) * 10, T, t_, .35); word(im, lb, IT(900, 40), 360, 660, T, t_ + .05, PUR)
    ring(im, 360, 610, 250, T * 1.6, PUR, .25, 3, 22)
    for j, s_ in enumerate(e.get("fuentes", [])[:2]):
        p = prog(t, 1 + j * .2, 1.4 + j * .2)
        if p > 0:
            tl = text_layer(s_, SANS(500, 15), WHITE); band = Image.new("RGBA", (tl.width + 24, tl.height + 8), INK + (190,)); band.alpha_composite(tl, (12, 4)); paste(im, band, 360, 1000 + j * 26, p)
    return im

HITS = []
def hits():
    if not HITS:
        HITS.extend([.15] + [SEG[f"L{i}"] + .1 for i in range(1, N)])
        for k, e in enumerate(ESC):
            for n in e.get("notas", []): HITS.append(wx(k, n.get("en")))
    return HITS
def frame(T):
    name = [n for n in ORDER if T >= SEG[n]][-1]; idx = ORDER.index(name); img = scene(name, T); dc = T - SEG[name]
    nxt = SEG[ORDER[idx + 1]] if idx + 1 < len(ORDER) else DUR
    img = scale_about(img, 1 + .035 * clamp01(dc / max(1, nxt - SEG[name])), bg=WHITE + (255,))
    pb = is_purple(idx) and ESC[idx]["tipo"] != "cta"
    particles(img, T + idx * 7, WHITE if pb else LIL, .3)
    if idx % 2 == 0: brackets(img, dc, WHITE if pb else PUR, .8)
    paste(img, text_layer("@DuplexDragon_", SANS(600, 18), WHITE if pb else PUR), 40, 128, .7, "lm")
    if idx > 0 and dc < .18:
        p = dc / .18; lay = canvas(); d = ImageDraw.Draw(lay); x = lerp(-200, W + 900, p)
        d.polygon([(x - 900, 0), (x, 0), (x - 500, H), (x - 1400, H)], fill=PUR + (255,)); img.alpha_composite(lay)
    s = 1 + .06 * (1 - eo(clamp01(dc / .35))) if idx > 0 else 1; img = scale_about(img, s, bg=WHITE + (255,))
    img = S.impact_fx(img, T, hits())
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
    Sx = {k: rd(A + k + ".48.wav") for k in ("pop", "shimmer", "braam", "hit808", "swoosh")}
    k = N - 1; last = ESC[-1]["tipo"] == "cta"
    ev = [("braam", 0.0, .7), ("hit808", 0.0, .6)] + [("swoosh", SEG[n] - .2, .55) for n in ORDER[1:]] + [("hit808", h0, .5) for h0 in hits()]
    if last: ev += [("pop", wx(k, "comentarios"), .6), ("pop", wx(k, "compártelo"), .6), ("pop", wx(k, "sígueme"), .7), ("shimmer", wx(k, "sígueme"), .4)]
    for k_, t0, g in ev:
        s = Sx[k_]; j = max(0, int(t0 * SR)); n = min(len(s), Ns - j)
        if n > 0: fx[j:j + n] += s[:n] * g
    for name, arr in (("voz.wav", vox), ("sfx.wav", fx * .55)):
        w = wave.open(os.path.join(PD, name), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(arr, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(PD, "voz.wav"), "-filter_complex",
                    f"[0:a]loudnorm=I=-15:TP=-1.5:LRA=11,apad=whole_dur={DUR},atrim=0:{DUR}[o]", "-map", "[o]", "-ar", "48000", os.path.join(PD, "voz_pro.wav")], check=True)
    song = SONG if os.path.exists(SONG) else None      # sin canción en audio/musica/: va sin música de fondo
    if song is None:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(PD, "voz_pro.wav"), "-i", os.path.join(PD, "sfx.wav"), "-filter_complex",
                        f"[0:a][1:a]amix=inputs=2:normalize=0:duration=first,atrim=0:{DUR},afade=t=out:st={DUR - 1.5}:d=1.5,alimiter=limit=0.95[a]",
                        "-map", "[a]", "-ar", "48000", out], check=True); return
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(PD, "voz_pro.wav"), "-stream_loop", "-1", "-i", song, "-i", os.path.join(PD, "sfx.wav"), "-filter_complex",
                    f"[0:a]asplit=2[vx][key];[1:a]aresample=48000,equalizer=f=3000:t=q:w=1.2:g=-4,volume=0.34[m];"
                    f"[m][key]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=350[md];"
                    f"[vx][md][2:a]amix=inputs=3:normalize=0:duration=first,atrim=0:{DUR},afade=t=out:st={DUR - 1.5}:d=1.5,alimiter=limit=0.95[a]",
                    "-map", "[a]", "-ar", "48000", out], check=True)

if __name__ == "__main__":
    if "--preview" in sys.argv:
        ts = [DUR * (i + .5) / 48 for i in range(48)]; ims = [frame(x).resize((W // 4, H // 4)) for x in ts]
        sh = Image.new("RGB", (W // 4 * 8, H // 4 * 6))
        for i, x in enumerate(ims): sh.paste(x, ((i % 8) * W // 4, (i // 8) * H // 4))
        sh.save(os.path.join(PD, "preview.jpg"), quality=85); print("preview", os.path.join(PD, "preview.jpg"), round(DUR, 2)); sys.exit()
    out = _args[1] if len(_args) > 1 else os.path.join(PD, "video.mp4"); mix = os.path.join(PD, "mezcla.wav"); audio(mix)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", mix,
           "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k", "-t", str(DUR),
           "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait(); print("OK", out, round(DUR, 2))
