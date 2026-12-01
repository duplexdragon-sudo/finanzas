"""Portada IG del truco de la volea de exterior de FC 27: mismo estilo que portada_tpl (blanco con cuadrícula, cinta morada, pastilla negra)."""
import os
from PIL import Image, ImageDraw, ImageFilter
import render_fc_skills as F
import render_smg as S
from render_smg import PUR, WHITE, INK, LIL, ANTON, IT, paste, text_layer, shadow, bg, brackets
B = os.path.abspath(".."); O = f"{B}/fc2"
import render_loud as L
def fit(txt, size, maxw):
    f = ANTON(size)
    while f.getlength(txt) > maxw: size -= 2; f = ANTON(size)
    return f
im = bg("w")
t = "GOLAZO DE EXTERIOR"; rib = Image.new("RGBA", (580, 92), PUR + (255,)); ImageDraw.Draw(rib).text((290, 48), t, font=fit(t, 88, 540), fill=WHITE, anchor="mm"); paste(im, rib, 360, 245)
caps = [F.cap(k, 72) for k in ("R3", "L2", "L1", "O")]; x = 360 - (sum(c.width for c in caps) + 3 * 34) / 2
for i, c in enumerate(caps):
    paste(im, c, x + c.width / 2, 375)
    if i: paste(im, text_layer("›" if i == 1 else "+", ANTON(50), PUR), x - 17, 373)
    x += c.width + 34
pt = "TRUCO FC 27"; pf = fit(pt, 62, 540); pw = int(pf.getlength(pt)) + 90
p = Image.new("RGBA", (pw, 96)); d = ImageDraw.Draw(p); d.rounded_rectangle((0, 0, pw - 1, 95), 48, fill=INK + (255,)); d.text((pw / 2, 50), pt, font=pf, fill=WHITE, anchor="mm"); paste(im, shadow(p, 10, 10, .3), 360, 505)

fr = Image.open(f"{O}/cut_src.png").convert("RGBA").crop((180, 450, 180 + 500, 450 + 340)).resize((560, 380), Image.LANCZOS); suj = L.rcard(fr, 32, WHITE)
paste(im, shadow(suj, 10, 10, .3), 360, 770)
q = "¿Lo vas a probar?"; qf = IT(900, 72)
while qf.getlength(q) > 580: qf = IT(900, qf.size - 2)
bb = qf.getbbox(q); ql = Image.new("RGBA", (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40))
ImageDraw.Draw(ql).text((20 - bb[0], 20 - bb[1]), q, font=qf, fill=PUR, stroke_width=7, stroke_fill=WHITE); paste(im, ql, 360, 1010)
brackets(im, 2, PUR, .9)
out = im.convert("RGB").resize((2160, 3840), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
out.save(f"{O}/portada_volea_ig.jpg", quality=96, subsampling=0)
out.crop((0, 570, 2160, 3270)).save(f"{O}/portada_volea_ig_4x5.jpg", quality=96, subsampling=0)
a = out.resize((540, 960)); b = Image.open(f"{O}/portada_volea_ig_4x5.jpg").resize((540, 675))
s = Image.new("RGB", (1100, 960), "white"); s.paste(a, (0, 0)); s.paste(b, (560, 0)); s.save(f"{O}/chk_portada.jpg"); print("ok")
