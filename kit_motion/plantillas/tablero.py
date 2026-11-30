#!/usr/bin/env python3
"""Plantilla 'tablero de investigación' (ingeniería inversa del video 3 de Carlos; serie Gambino 19).
Un tablero sobre una mesa; la cámara viaja de papel en papel con poca profundidad de campo; todo el texto va escrito en los papeles.

Uso:
  python3 tablero.py <carpeta_proyecto> --preview 1,5,9      → preview.jpg
  python3 tablero.py <carpeta_proyecto> salida.mp4            → video 1080×1920
La carpeta del proyecto lleva:
  guion.json  (lista de frases)      voz/lNN.wav + voz/lNN.json  (de herramientas/gen_voz.py)
  caso.json   (piezas del tablero, cámara y tema; ver ../ejemplo/caso.json)
Temas: "gambino" (Gloock + paletas Linen/Dolphin/Amethyst y Merino/Rock Blue/Venice Blue),
       "lluvia"  (Cormorant Garamond itálica + grises Shadow Black…Misty White), "clasico" (corcho e hilo rojo)."""
import os, sys, math, json, wave, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); FU = os.path.join(KIT, "fuentes"); AU = os.path.join(KIT, "audio")
W, H, FPS = 720, 1280, 30
def F(n, s): return ImageFont.truetype(os.path.join(FU, n), s)
MONO = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", s)
MONOR = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", s)
HAND = lambda s: F("permanent-marker.ttf", s); SANS = lambda s: F("poppins-600-normal.ttf", s)
TEMAS = {
    "gambino": dict(titulo=lambda s: F("gloock-400.ttf", s), mesa=(12, 52, 74), tablero=(101, 90, 124), marco=(171, 146, 191), papel=(253, 241, 226), papel2=(245, 238, 221),
                    nota1=(171, 146, 191), nota2=(132, 179, 206), hilo=(132, 179, 206), acento=(22, 88, 123), tinta=(40, 36, 52), titulo_col=(101, 90, 124), tibio=False),
    "lluvia": dict(titulo=lambda s: F("cormorant-garamond-700-italic.ttf", s), mesa=(18, 18, 18), tablero=(62, 62, 62), marco=(105, 105, 105), papel=(227, 227, 227), papel2=(210, 210, 210),
                   nota1=(168, 168, 168), nota2=(227, 227, 227), hilo=(227, 227, 227), acento=(18, 18, 18), tinta=(18, 18, 18), titulo_col=(18, 18, 18), tibio=False),
    "clasico": dict(titulo=lambda s: F("anton-400-normal.ttf", s), mesa=(52, 36, 26), tablero=(176, 134, 92), marco=(90, 62, 40), papel=(238, 232, 218), papel2=(246, 244, 238),
                    nota1=(246, 222, 110), nota2=(240, 160, 150), hilo=(160, 20, 24), acento=(175, 25, 30), tinta=(30, 28, 26), titulo_col=(30, 28, 26), tibio=True)}
rng = np.random.default_rng(7)

def noise(w, h, base, amt=8):
    return Image.fromarray(np.clip(np.array(base, np.float32)[None, None] + rng.normal(0, amt, (h, w, 1)), 0, 255).astype(np.uint8), "RGB").convert("RGBA")
def papel(w, h, base):
    p = noise(w, h, base, 6); st = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(st)
    for _ in range(3):
        x, y, r = rng.integers(0, w), rng.integers(0, h), rng.integers(40, 160); d.ellipse((x - r, y - r, x + r, y + r), fill=(120, 95, 60, 18))
    p.alpha_composite(st.filter(ImageFilter.GaussianBlur(30))); return p
def T(d, xy, s, f, fill, anchor="la"): d.text(xy, s, font=f, fill=fill, anchor=anchor)

# ---------- tipos de pieza (todas leen sus textos de caso.json) ----------
def pz_documento(t, it):
    """Documento con título y filas campo/valor. it: titulo, sub, filas [[campo, valor]], pie"""
    p = papel(620, 800, t["papel"]); d = ImageDraw.Draw(p)
    if it.get("sub"): T(d, (40, 36), it["sub"], MONOR(20), t["tinta"])
    T(d, (40, 66), it["titulo"], t["titulo"](72), t["titulo_col"]); d.line((40, 160, 580, 160), fill=t["tinta"], width=3)
    for k, (a, b) in enumerate(it.get("filas", [])): T(d, (40, 195 + k * 66, ), a, MONO(24), t["tinta"]); T(d, (220, 195 + k * 66), b, MONOR(26), t["tinta"])
    if it.get("pie"): T(d, (40, 720), it["pie"], MONOR(22), t["tinta"])
    return p
def pz_nota(t, it):
    """Nota adhesiva escrita a mano. it: lineas, color ('nota1'|'nota2'), tam"""
    w, h, size = it.get("w", 440), it.get("h", 400), it.get("tam", 60); p = noise(w, h, t[it.get("color", "nota1")], 5); d = ImageDraw.Draw(p)
    y = h / 2 - (len(it["lineas"]) - 1) * size * .62
    for k, ln in enumerate(it["lineas"]): T(d, (w / 2, y + k * size * 1.2), ln, HAND(size), t["tinta"], "mm")
    return p
def pz_polaroid(t, it):
    """Polaroid con un cartel o una foto (it.foto = ruta) y texto escrito abajo. it: titulo, lineas, pie"""
    p = Image.new("RGBA", (520, 620), t["papel2"] + (255,)); d = ImageDraw.Draw(p)
    if it.get("foto"):
        ph = Image.open(it["foto"]).convert("RGBA"); s = max(460 / ph.width, 440 / ph.height); ph = ph.resize((int(ph.width * s), int(ph.height * s)))
        ph = ph.crop(((ph.width - 460) // 2, (ph.height - 440) // 2, (ph.width - 460) // 2 + 460, (ph.height - 440) // 2 + 440))
    else:
        ph = noise(460, 440, t["acento"], 8); dd = ImageDraw.Draw(ph); T(dd, (230, 150), it.get("titulo", ""), t["titulo"](110), t["papel"], "mm")
        for k, ln in enumerate(it.get("lineas", [])): T(dd, (230, 270 + k * 44), ln, MONOR(28), t["papel"], "mm")
    p.alpha_composite(ph, (30, 30)); T(d, (260, 545), it.get("pie", ""), HAND(38), t["tinta"], "mm"); return p
def pz_ficha(t, it):
    """Ficha tipo foto policial (silueta o foto real con it.foto). it: nombre, rol, ancho"""
    w = it.get("ancho", 420); p = Image.new("RGBA", (w, int(w * 1.3)), t["papel2"] + (255,)); h = int(w * 1.0)
    if it.get("foto"):
        ph = Image.open(it["foto"]).convert("RGBA"); s = max((w - 40) / ph.width, h / ph.height); ph = ph.resize((int(ph.width * s), int(ph.height * s))).crop((0, 0, w - 40, h))
    else:
        ph = noise(w - 40, h, t["nota2"], 6); d0 = ImageDraw.Draw(ph); cx = (w - 40) / 2
        d0.ellipse((cx - w * .2, h * .16, cx + w * .2, h * .5), fill=t["acento"]); d0.rounded_rectangle((cx - w * .38, h * .52, cx + w * .38, h * 1.1), int(w * .2), fill=t["acento"])
    d0 = ImageDraw.Draw(ph)
    for k in range(4): y = h * .12 + k * h * .2; d0.line((w - 100, y, w - 50, y), fill=(230, 230, 230), width=3)
    p.alpha_composite(ph, (20, 20)); d = ImageDraw.Draw(p); T(d, (w / 2, w * 1.08), it["nombre"], HAND(int(w * .1)), t["tinta"], "mm")
    T(d, (w / 2, w * 1.2), it.get("rol", ""), MONOR(int(w * .06)), t["tinta"], "mm"); return p
def pz_lista(t, it):
    """Documento con lista y sello. it: titulo, items [[izq, der]], texto, sello"""
    p = papel(640, 820, t["papel"]); d = ImageDraw.Draw(p); T(d, (40, 26), it["titulo"], t["titulo"](54), t["titulo_col"]); d.line((40, 96, 600, 96), fill=t["tinta"], width=3)
    for k, (a, b) in enumerate(it.get("items", [])): T(d, (40, 130 + k * 52), f"- {a}", MONOR(28), t["tinta"]); T(d, (600, 130 + k * 52), b, MONO(26), t["acento"], "ra")
    for k, ln in enumerate(it.get("texto", [])): T(d, (40, 470 + k * 38), ln, MONOR(26), t["tinta"])
    if it.get("sello"):
        st = Image.new("RGBA", (520, 170)); ds = ImageDraw.Draw(st); ds.rounded_rectangle((6, 6, 514, 164), 16, outline=t["acento"] + (230,), width=10)
        f = t["titulo"](90)
        while f.getlength(it["sello"]) > 470: f = t["titulo"](f.size - 4)
        T(ds, (260, 86), it["sello"], f, t["acento"] + (230,), "mm"); p.alpha_composite(st.rotate(-9, expand=True, resample=Image.BICUBIC), (40, 560))
    return p
def pz_cartel(t, it):
    """Cartel con el nombre de la serie arriba del tablero. it: titulo, sub"""
    p = papel(1300, 300, t["papel"]); d = ImageDraw.Draw(p); T(d, (650, 120), it["titulo"], t["titulo"](190), t["titulo_col"], "mm")
    T(d, (650, 245), it.get("sub", ""), MONO(40), t["acento"], "mm"); return p
TIPOS = dict(documento=pz_documento, nota=pz_nota, polaroid=pz_polaroid, ficha=pz_ficha, lista=pz_lista, cartel=pz_cartel)

def poner(board, piece, cx, cy, rot, t, pin=True):
    pc = piece.rotate(rot, expand=True, resample=Image.BICUBIC); sh = Image.new("RGBA", pc.size)
    sh.putalpha(pc.getchannel("A").point(lambda v: int(v * .55)).filter(ImageFilter.GaussianBlur(14)))
    board.alpha_composite(sh, (int(cx - pc.width / 2 + 14), int(cy - pc.height / 2 + 22))); board.alpha_composite(pc, (int(cx - pc.width / 2), int(cy - pc.height / 2)))
    px, py = cx, cy - piece.height / 2 + 26
    if pin:
        d = ImageDraw.Draw(board); d.ellipse((px - 16, py - 12, px + 28, py + 30), fill=(0, 0, 0, 90)); d.ellipse((px - 20, py - 20, px + 20, py + 20), fill=t["acento"] + (255,))
        d.ellipse((px - 8, py - 12, px + 2, py - 2), fill=(255, 255, 255, 140))
    return px, py

class Proyecto:
    def __init__(s, carpeta):
        s.D = os.path.abspath(carpeta); s.C = json.load(open(os.path.join(s.D, "caso.json"))); s.t = TEMAS[s.C.get("tema", "gambino")]
        frases = json.load(open(os.path.join(s.D, "guion.json"))); s.LS, s.DL = [], []; t = .4
        for i in range(len(frases)):
            wv = os.path.join(s.D, "voz", f"l{i:02d}.wav")
            if os.path.exists(wv): w = wave.open(wv); d = w.getnframes() / w.getframerate()
            else: d = json.load(open(os.path.join(s.D, "voz", f"l{i:02d}.json")))["character_end_times_seconds"][-1] + .1   # sin audio: solo tiempos
            s.LS.append(t); s.DL.append(d); t += d + .25
        s.DUR = t + 1.2; s.build()
    def build(s):
        t = s.t; BW, BH = 2600, 3600; mesa = noise(BW, BH, t["mesa"], 9); dt = ImageDraw.Draw(mesa)
        for y in range(0, BH, 18): dt.line((0, y, BW, y + int(rng.integers(-6, 6))), fill=tuple(max(0, c - 10) for c in t["mesa"]) + (70,), width=3)
        tab = noise(2200, 3200, t["tablero"], 12); fr = Image.new("RGBA", (2280, 3280), t["marco"] + (255,)); fr.alpha_composite(tab, (40, 40))
        sh = Image.new("RGBA", fr.size); sh.putalpha(Image.new("L", fr.size, 140)); mesa.alpha_composite(sh.filter(ImageFilter.GaussianBlur(30)), (180, 200)); mesa.alpha_composite(fr, (160, 160))
        pins = {}; s.final = None
        for it in s.C["piezas"]:
            pc = TIPOS[it["tipo"]](t, it)
            if it.get("cae_al_final"): s.final = (pc, it); continue
            pins[it.get("id", str(len(pins)))] = poner(mesa, pc, it["x"], it["y"], it.get("giro", 0), t, it.get("chinche", True))
        d = ImageDraw.Draw(mesa)
        for a, b in s.C.get("hilos", []):
            (x0, y0), (x1, y1) = pins[a], pins[b]
            for o in (0, 2): d.line((x0, y0 + o, x1, y1 + o), fill=t["hilo"] + (255,), width=5)
        s.B = mesa
    def cam(s, T):
        K = s.C["camara"]; pts = [(0.0 if i == 0 else max(0, s.LS[k["frase"]] - .2), k) for i, k in enumerate(K)]
        for (ta, a), (tb, b) in zip(pts, pts[1:]):
            if T <= tb:
                hold = ta + .5 * (tb - ta); p = 0 if T < hold else (T - hold) / max(.01, tb - hold); p = p * p * (3 - 2 * p); dr = (T - ta) * 10
                v = [a[k] + (b[k] - a[k]) * p for k in ("x", "y", "ancho", "giro")]; return v[0] + dr, v[1] - dr * .4, v[2] * (1 - .02 * min(1, (T - ta) / 3)), v[3], p
        a = pts[-1][1]; e = T - pts[-1][0]; return a["x"] + e * 25, a["y"] - e * 30, a["ancho"] * (1 - .05 * e), a.get("giro", 0) + e * .8, 0
    def frame(s, T):
        cx, cy, vw, rot, mov = s.cam(T); vh = vw * H / W; tilt = .09; sx, sy = vw / 2, vh / 2; c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        R = lambda dx, dy: (cx + dx * c - dy * sn, cy + dx * sn + dy * c)
        quad = R(-sx * (1 + tilt), -sy) + R(-sx * (1 - tilt * .3), sy) + R(sx * (1 - tilt * .3), sy) + R(sx * (1 + tilt), -sy); src = s.B
        if s.final:
            pc, it = s.final; t0 = s.LS[it["cae_al_final"]] - .1
            if T > t0:
                p = min(1, (T - t0) / .35); src = s.B.copy(); k = 1.6 - .6 * (p * p * (3 - 2 * p)); sp = pc.rotate(-2, expand=True, resample=Image.BICUBIC); sp = sp.resize((int(sp.width * k), int(sp.height * k)))
                sh = Image.new("RGBA", sp.size); sh.putalpha(sp.getchannel("A").point(lambda v: int(v * .6 * p)).filter(ImageFilter.GaussianBlur(20)))
                src.alpha_composite(sh, (int(it["x"] - sp.width / 2 + 30 * k), int(it["y"] - sp.height / 2 + 40 * k))); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * min(1, p * 2))))
                src.alpha_composite(sp, (int(it["x"] - sp.width / 2), int(it["y"] - sp.height / 2)))
        im = src.transform((W, H), Image.QUAD, quad, resample=Image.BICUBIC).convert("RGB"); a = np.asarray(im).astype(np.float32)
        bl = np.asarray(im.filter(ImageFilter.GaussianBlur(5 + 6 * mov))).astype(np.float32); yy, xx = np.mgrid[:H, :W]
        dist = np.sqrt(((xx - W / 2) / (W * .55)) ** 2 + ((yy - H * .46) / (H * .42)) ** 2); k = np.clip((dist - .45) / .5, 0, 1)[..., None]; a = a * (1 - k) + bl * k
        a = a * np.clip(1.12 - .5 * dist, .3, 1.12)[..., None] * (np.array([1.04, .98, .9]) if s.t["tibio"] else 1)
        a = np.clip(a + rng.normal(0, 2.5, (H, W, 1)), 0, 255).astype(np.uint8); out = Image.fromarray(a).convert("RGBA")
        if s.C.get("marca"): ImageDraw.Draw(out).text((40, 175), s.C["marca"], font=SANS(18), fill=(255, 255, 255, 170), anchor="lm")
        if T < .1: out = Image.blend(out, Image.new("RGBA", (W, H), (0, 0, 0, 255)), 1 - T / .1)
        if T > s.DUR - .9: out = Image.blend(out, Image.new("RGBA", (W, H), (0, 0, 0, 255)), min(1, (T - (s.DUR - .9)) / .8))
        return out.convert("RGB")
    def audio(s, out):
        SR = 48000; Ns = int(s.DUR * SR); vox = np.zeros((Ns, 2), np.float32)
        def rd(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float32) / 32768
        for i, t0 in enumerate(s.LS):
            v = rd(os.path.join(s.D, "voz", f"l{i:02d}.wav")); j = int(t0 * SR); n = min(len(v), Ns - j); vox[j:j + n] += v[:n]
        fx = np.zeros((Ns, 2), np.float32); ev = [("swoosh", s.LS[i] - .5, .35) for i in range(1, len(s.LS))]
        if s.final: t0 = s.LS[s.final[1]["cae_al_final"]]; ev += [("impact", t0 - .05, .6), ("boom", t0, .4), ("riser", t0 - 1.6, .25)]
        for k, t0, g in ev:
            x = rd(os.path.join(AU, k + ".mp3")); j = max(0, int(t0 * SR)); n = min(len(x), Ns - j)
            if n > 0: fx[j:j + n] += x[:n] * g
        mix = np.clip(vox / max(1e-3, np.abs(vox).max()) * .9 + fx * .5, -1, 1)
        w = wave.open(out + ".raw.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
        musica = s.C.get("musica"); cmd = ["ffmpeg", "-v", "error", "-y", "-i", out + ".raw.wav"]
        if musica:
            cmd += ["-i", os.path.join(s.D, musica), "-filter_complex", f"[0:a]loudnorm=I=-14:TP=-1.5,asplit=2[v][k];[1:a]aresample=48000,lowpass=f=3500,volume=0.22[m];[m][k]sidechaincompress=threshold=0.02:ratio=8[md];[v][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]", "-map", "[a]"]
        else: cmd += ["-af", "loudnorm=I=-14:TP=-1.5"]
        subprocess.run(cmd + ["-ar", "48000", out], check=True); os.remove(out + ".raw.wav")

if __name__ == "__main__":
    P = Proyecto(sys.argv[1]); a = sys.argv[2:]
    if "--preview" in a:
        ts = [float(x) for x in a[a.index("--preview") + 1].split(",")]; ims = [P.frame(x).resize((W // 2, H // 2)) for x in ts]
        sh = Image.new("RGB", (W // 2 * min(6, len(ims)), H // 2 * ((len(ims) + 5) // 6)))
        for k, x in enumerate(ims): sh.paste(x, ((k % 6) * W // 2, (k // 6) * H // 2))
        sh.save(os.path.join(P.D, "preview.jpg"), quality=85); print("preview.jpg listo · duración", round(P.DUR, 1), "s · frases en", [round(x, 1) for x in P.LS]); sys.exit()
    out = a[0]; mix = out + ".mezcla.wav"; P.audio(mix)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", mix, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k",
                          "-t", str(P.DUR), "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for k in range(int(P.DUR * FPS)): p.stdin.write(P.frame(k / FPS).tobytes())
    p.stdin.close(); p.wait(); os.remove(mix); print("OK", out, round(P.DUR, 1), "s")
