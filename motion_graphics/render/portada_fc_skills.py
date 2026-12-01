"""Portada IG de la guía de trucos de FC 27: mismo estilo que portada_tpl (blanco con cuadrícula, cinta morada, pastilla negra)."""
import os
from PIL import Image, ImageDraw, ImageFilter
import render_fc_skills as F
import render_smg as S
from render_smg import PUR, WHITE, INK, LIL, ANTON, IT, paste, text_layer, shadow, bg, brackets
B = os.path.abspath(".."); O = f"{B}/fc_skills"
def fit(txt, size, maxw):
    f = ANTON(size)
    while f.getlength(txt) > maxw: size -= 2; f = ANTON(size)
    return f
im = bg("w")
t = "5 TRUCOS DE FC 27"; rib = Image.new("RGBA", (580, 92), PUR + (255,)); ImageDraw.Draw(rib).text((290, 48), t, font=fit(t, 88, 540), fill=WHITE, anchor="mm"); paste(im, rib, 360, 245)
caps = [F.cap(k, 96) for k in ("L2", "R2", "RU")]; x = 360 - (sum(c.width for c in caps) + 2 * 50) / 2
for i, c in enumerate(caps):
    paste(im, c, x + c.width / 2, 375)
    if i: paste(im, text_layer("+", ANTON(54), PUR), x - 25, 373)
    x += c.width + 50
pt = "TECLA POR TECLA"; pf = fit(pt, 62, 540); pw = int(pf.getlength(pt)) + 90
p = Image.new("RGBA", (pw, 96)); d = ImageDraw.Draw(p); d.rounded_rectangle((0, 0, pw - 1, 95), 48, fill=INK + (255,)); d.text((pw / 2, 50), pt, font=pf, fill=WHITE, anchor="mm"); paste(im, shadow(p, 10, 10, .3), 360, 505)
F.ring(im, 360, 770, 300, 2.0, PUR, .35, 3, 22); F.ring(im, 360, 770, 250, -1.0, F.GREEN, .35, 3, 24)
suj = Image.open(f"{O}/sujeto.png"); suj = suj.resize((620, int(suj.height * 620 / suj.width)), Image.LANCZOS)
paste(im, shadow(suj, 10, 10, .3), 360, 765)
q = "¿Cuál usas primero?"; qf = IT(900, 72)
while qf.getlength(q) > 580: qf = IT(900, qf.size - 2)
bb = qf.getbbox(q); ql = Image.new("RGBA", (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40))
ImageDraw.Draw(ql).text((20 - bb[0], 20 - bb[1]), q, font=qf, fill=PUR, stroke_width=7, stroke_fill=WHITE); paste(im, ql, 360, 1010)
brackets(im, 2, PUR, .9)
out = im.convert("RGB").resize((2160, 3840), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
out.save(f"{O}/portada_fc27_ig.jpg", quality=96, subsampling=0)
out.crop((0, 570, 2160, 3270)).save(f"{O}/portada_fc27_ig_4x5.jpg", quality=96, subsampling=0)
a = out.resize((540, 960)); b = Image.open(f"{O}/portada_fc27_ig_4x5.jpg").resize((540, 675))
s = Image.new("RGB", (1100, 960), "white"); s.paste(a, (0, 0)); s.paste(b, (560, 0)); s.save(f"{O}/chk_portada.jpg"); print("ok")
