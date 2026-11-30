# Kit de motion graphics de Carlos (@DuplexDragon_): empieza aquí

Esta carpeta tiene lo **básico para que otro Claude renderice** los videos de Carlos sin depender de nada de una sesión anterior: plantillas, fuentes, efectos, paletas y herramientas de revisión.

Antes de editar cualquier cosa, lee **`../CLAUDE.md`**. Ahí están todas las reglas que Carlos fue corrigiendo video a video. Se cumplen siempre.

## 1. Qué hay en la carpeta

| Carpeta o archivo | Contenido |
|---|---|
| `plantillas/tablero.py` | Estilo **tablero de investigación** (serie *Gambino 19*): la cámara viaja de papel en papel sobre un tablero. Todo sale de un `caso.json`. |
| `ejemplo/` | Proyecto de ejemplo listo (caso BONK): `guion.json`, `caso.json` y los tiempos de la voz (`voz/*.json`). |
| `fuentes/` | Tipografías gratuitas (licencia OFL): Anton, Gloock, Cormorant Garamond itálica, Playfair itálica, Poppins, Montserrat, Oswald y Permanent Marker. |
| `audio/` | Efectos cortos en MP3: whoosh, swoosh, pop, impact, boom, riser, braam, hit808, glitch, shimmer, cheer, clink, punch, rewind, typing y crowd. |
| `paletas.json` | Paletas de Carlos: *Gambino* morado y azul, *Lluvia* (grises) y la morada de *Duplex Dragon*. |
| `herramientas/gen_voz.py` | Voz de Andrés en ElevenLabs (eleven_v4, a 1,1×) con tiempos por letra. |
| `herramientas/quietos.py` | Detecta tramos quietos. Siempre tiene que dar 0. |
| `herramientas/colorista.py`, `igualar.py`, `uniforme.py` | Agente colorista: scopes, shot match y color uniforme. Ver la skill `../.claude/skills/colorista`. |

**Otras guías del repositorio:**
- `../motion_graphics/docs/`: ingenierías inversas, estructura de los videos de noticias y manual de redes.
- `../motion_graphics/render/`: los renders completos de cada video que ya se hizo, como referencia.

## 2. Requisitos
- Python 3 con `pillow`, `numpy`, `rembg` (para recortes) y `fonttools`.
- `ffmpeg` instalado.
- **Voz:** acceso a `api.elevenlabs.io` con la clave de Carlos **configurada en el entorno**. La clave nunca va en el repositorio.
- **Material de Carlos** (fotos, clips, música): no está en GitHub. Él lo manda como adjunto 📎 o por Drive (se baja con `gdown`).

## 3. Probar que todo funciona (sin voz)
```bash
cd kit_motion
python3 plantillas/tablero.py ejemplo --preview 0.5,8,25,40
```
Deja `ejemplo/preview.jpg`. Para cambiar el look, en `ejemplo/caso.json` pon `"tema": "lluvia"` o `"clasico"`.

## 4. Hacer un video nuevo de tablero
1. Crea una carpeta (por ejemplo `proyectos/mi_caso/`) con un `guion.json`: una lista de frases cortas, verificadas en la web.
2. Genera la voz con `python3 herramientas/gen_voz.py proyectos/mi_caso`.
3. Copia `ejemplo/caso.json` y cámbialo:
   - `piezas`: cada papel, con su `tipo`, sus textos y su posición (`x`, `y`, `giro`). El tablero mide 2600×3600.
     - Tipos: `cartel`, `documento`, `nota`, `polaroid`, `ficha` y `lista`.
     - `ficha` y `polaroid` aceptan una `foto` real (ruta).
     - `"cae_al_final": N` hace que esa pieza caiga sobre el tablero en la frase N.
   - `hilos`: pares de `id` que se unen con hilo.
   - `camara`: un punto por frase (`frase`, `x`, `y`, `ancho` visible, `giro`).
   - `musica`: ruta a la canción dentro del proyecto, o `null`.
4. Revisa con `--preview` hasta que no haya textos encimados ni partes vacías. Después:
   ```bash
   python3 plantillas/tablero.py proyectos/mi_caso salida.mp4
   ```
5. **Revisiones antes de entregar:**
   - `python3 herramientas/quietos.py salida.mp4` tiene que dar 0 tramos quietos;
   - el volumen tiene que quedar entre −13 y −14 LUFS: `ffmpeg -i salida.mp4 -af ebur128 -f null -`.

## 5. Temas del tablero
| Tema | Tipografía de títulos | Colores |
|---|---|---|
| `gambino` | Gloock | Linen, Dolphin, Amethyst, Merino, Rock Blue, Venice Blue |
| `lluvia` | Cormorant Garamond itálica | Shadow Black, Stormy Gray, Rainy Slate, Wet Concrete, Misty White |
| `clasico` | Anton | Corcho, papel crema e hilo rojo |

## 6. Reglas que no se negocian (resumen; el detalle está en `../CLAUDE.md`)
- Todo dato se verifica en la web. Lo no oficial se dice "según reportes".
- Nunca generar rostros de personas reales: se usan fotos de archivo o de prensa.
- Nada de texto encima de caras ni de otros textos. Respetar la zona segura de TikTok e IG.
- Lo que se ve tiene que coincidir con lo que dice la voz en ese momento.
- Videos de Valorant: solo @DuplexDragon_. Videos de LoL: marca XE en todo el video.
- Cada regla nueva que pida Carlos se agrega a `../CLAUDE.md` y se sube a GitHub.
- No subir a GitHub videos, audios pesados, claves ni tokens.
