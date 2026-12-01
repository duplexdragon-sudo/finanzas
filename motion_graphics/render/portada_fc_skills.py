import os
from PIL import Image, ImageDraw
import render_fc_skills as F
from render_smg import PUR, WHITE, ANTON, IT, paste, text_layer, shadow
B = os.path.abspath(".."); O = f"{B}/fc_skills"
im = F.pur(1.3, "L1")
paste(im, F.chip("TECLA POR TECLA", F.GREEN, WHITE, 34), 360, 215)
paste(im, shadow(text_layer("5 TRUCOS", ANTON(150), WHITE), 6, 6, .3), 360, 320)
paste(im, shadow(text_layer("DE FC 27", ANTON(104), WHITE), 6, 6, .3), 360, 445)
caps = [F.cap(k, 96) for k in ("L2", "R2", "RU")]; x = 360 - (sum(c.width for c in caps) + 2 * 50) / 2
for i, c in enumerate(caps):
    paste(im, c, x + c.width / 2, 575)
    if i: paste(im, text_layer("+", ANTON(54), WHITE), x - 25, 573)
    x += c.width + 50
suj = Image.open(f"{O}/sujeto.png"); suj = suj.resize((580, int(suj.height * 580 / suj.width)), Image.LANCZOS)
F.ring(im, 360, 790, 320, 2.0, WHITE, .25, 3, 22)
paste(im, shadow(suj, 10, 10, .35), 360, 800)
paste(im, text_layer("¿Cuál usas primero?", IT(900, 52), WHITE), 360, 990)
paste(im, text_layer("@DuplexDragon_", F.SANS(600, 22), WHITE), 360, 1040)
big = im.convert("RGB").resize((2160, 3840), Image.LANCZOS); big.save(f"{O}/portada_fc27_ig.jpg", quality=93)
big.crop((0, 165 * 3, 2160, 165 * 3 + 2700)).save(f"{O}/portada_fc27_ig_4x5.jpg", quality=93)
a = big.resize((540, 960)); b = Image.open(f"{O}/portada_fc27_ig_4x5.jpg").resize((540, 675))
s = Image.new("RGB", (1100, 960), "white"); s.paste(a, (0, 0)); s.paste(b, (560, 0)); s.save(f"{O}/chk_portada.jpg"); print("ok")
