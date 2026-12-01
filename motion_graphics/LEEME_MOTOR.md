# Motor de videos de @DuplexDragon_ (Carlos), listo para correr

Este paquete trae **todo** lo que se usa para hacer los Reels de Carlos: el motor en Python, la plantilla genérica de noticias, las reglas, las fuentes, los efectos de sonido, la música, los íconos y las skills.

**Antes de hacer cualquier video, lee `REGLAS.md`.** Son las correcciones que Carlos hizo video tras video, y se cumplen siempre.

## 0. Correr la plantilla desde este repositorio (PC de Carlos / Productor)
El repo ya trae lo necesario para la plantilla, sin depender de material de otros videos:
- `motion_graphics/render/_plantilla_noticia.py` + `motor_base.py` (motor liviano: no carga fotos, voces ni clips de otros proyectos al importarse).
- `motion_graphics/fonts/` (Anton, Poppins, Playfair), `motion_graphics/audio/` (efectos `*.48.wav`).
- `motion_graphics/audio/musica/`: vacía a propósito (la música no se sube). Si no hay canción, el video sale sin música de fondo; para ponerla, copia el archivo ahí y escribe su nombre en `"musica"` del `noticia.json`.
- `motion_graphics/ejemplo_noticia/`: ejemplo con la voz en mp3 + tiempos (`voz/lXX.mp3` y `lXX.json`); el wav se crea solo al correr.
```
git pull
cd motion_graphics/render
python -X utf8 _plantilla_noticia.py ../ejemplo_noticia --preview
python -X utf8 _plantilla_noticia.py ../ejemplo_noticia ../ejemplo_noticia/video.mp4
```
Los clips y fotos de personas no se suben a GitHub: si un `noticia.json` apunta a un clip que no existe, la escena sale sin él.
Los demás scripts (render_c9, render_hush, etc.) necesitan su material completo: vienen en el zip `duplexdragon_motor.zip`.

## 1. Instalar (una sola vez)
- Python 3.10 o más nuevo.
- `pip install pillow numpy scipy fonttools`
- `pip install rembg onnxruntime`: solo hace falta para recortar personas.
- `ffmpeg` en el PATH.
- La clave de ElevenLabs en la variable de entorno `ELEVENLABS_API_KEY`. **Nunca** se escribe dentro de un archivo ni en el chat.

## 2. Qué hay en cada carpeta
| Carpeta | Qué tiene |
|---|---|
| `edit/` | Todos los scripts. Se corren **desde esta carpeta** (`cd edit`). |
| `edit/_plantilla_noticia.py` | **Plantilla genérica**: arma un Reel de noticia a partir de un `noticia.json`, sin escribir código. |
| `ejemplo_noticia/` | Proyecto de ejemplo: el `noticia.json`, la voz, el material, `preview.jpg` y `PRUEBA_plantilla.mp4`, que ya pasó las revisiones. |
| `fonts/` | Anton, Playfair, Poppins, Montserrat, Oswald, Gloock, Cormorant y otras. |
| `audio/` | Efectos (`*.48.wav`) y música (`audio/musica/`). |
| `roles/`, `marcas/` | Íconos de rol de Valorant y el logo XE de Xynapse. |
| `color/` | Herramientas del colorista (`colorista.py`, `igualar.py`, `uniforme.py`). |
| `skills/colorista/` | La skill de color. Se copia a `.claude/skills/`. |
| `kit_motion/` | Kit con la plantilla de tablero "Gambino 19", las paletas y las herramientas. |
| `docs/` | Ingeniería inversa, estructura de noticia, manual de redes (`REDES_SOCIALES.md`) y `APRENDIZAJE_MOTION.md`. |
| `c9/`, `hush/`, `lol/`, `xyn/`, `gta1/`… | Lo que cargan los scripts de esos videos: fotos, logos y voz. **No traen los clips de video**, que son material de Carlos y se reponen en cada proyecto. |

## 3. Hacer una noticia con la plantilla (lo que usa el Productor)
```
cd edit
mkdir ../mi_noticia                                  # con fotos/, logos/ y clips/
#  → escribir ../mi_noticia/noticia.json (copiar el de ejemplo_noticia y cambiarlo)
python3 _plantilla_noticia.py ../mi_noticia --guion  # crea guion.json
python3 gen_voz.py ../mi_noticia                     # voz de Andrés con tiempos por palabra
python3 _plantilla_noticia.py ../mi_noticia --preview    # mirar ../mi_noticia/preview.jpg (48 cuadros)
python3 _plantilla_noticia.py ../mi_noticia ../mi_noticia/video.mp4
```

**Tipos de escena del `noticia.json`.** Hay una escena por frase de la voz, y el detalle de cada una está al inicio de `_plantilla_noticia.py`:
- **`gancho`**: el tema primero, con un logo o una foto grande.
- **`titulo`**: chip, título y una foto, o un clip **completo** en 16:9. Lleva notas que entran justo cuando la voz dice su palabra (`"en"`).
- **`logos`**: equipos o rivales en blanco y morado. Puede destacar uno y poner "VS".
- **`fecha`**: calendario con el día, más notas de hora y mapa.
- **`cta`**: pregunta, "comenta", "compártelo" y el botón **+ SEGUIR** con la @DuplexDragon_. La voz tiene que decir "comentarios", "compártelo" y "sígueme".

**Cosas que hay que respetar en el guion:**
- Frases cortas.
- Los nombres en inglés se escriben como suenan ("Ráis of Kuín", "Héiven").
- GTA se escribe "Gé Té Á" y sin el "seis".
- En pantalla, los nombres van bien escritos.
- Todo lo que no sea oficial se dice "según reportes".

## 4. Revisiones obligatorias antes de publicar
```
NOTICIA=../mi_noticia python3 revisor_texto.py _plantilla_noticia 4   # debe dar CHOQUES: 0
python3 quietos.py ../mi_noticia/video.mp4                             # 0 tramos quietos
ffmpeg -i ../mi_noticia/video.mp4 -af ebur128 -f null -                # I: entre -13 y -14 LUFS
```
- Si una revisión falla, se corrige y se vuelve a renderizar.
- **Después de 3 intentos sin pasar, no se publica** y se le avisa a Carlos.
- Para otros scripts el revisor es igual: `python3 revisor_texto.py render_<proyecto> 4`.
- Para la entrega se comprime así: `ffmpeg -i video.mp4 -c:v libx264 -crf 22 -maxrate 6M -bufsize 12M -c:a aac -b:a 192k -movflags +faststart video_final.mp4`.

## 5. Qué script tomar de modelo según el tipo de video
| Video | Modelo |
|---|---|
| Noticia de equipo o fichaje (Valorant) | `render_c9.py`, o la plantilla |
| Guía de agente tecla por tecla | `render_hush.py` (con `synclip` y `SECT`) |
| Trucos de FC 27 | `render_fc_skills.py` (varios trucos) y `render_fc_truco.py` (uno solo) |
| Secretos de GTA VI | `render_gta_cheetah.py` y `render_gta_mandy.py` (gancho en pantalla dividida) |
| League of Legends (lleva la marca XE) | `render_lol.py` |
| Homenaje | `render_finest.py` |
| Investigación "Gambino 19" | `render_caso.py`, o `kit_motion/plantillas/tablero.py` |
| Publicidad para clientes | `render_gamebros.py` |
| Torneo y roster de Xynapse | `render_xyn.py` y `demo_espejo.py` (espejo roto y nombre con verificado) |
| Portadas (fondo blanco, nunca morado) | `portada_tpl.py`, `portada_fc_skills.py`, `portada_gta_cheetah.py` |

**Funciones que se reutilizan en todos:**
- `synclip`: la jugada cae justo en la palabra de la voz.
- `wx(k, "palabra")`: da el tiempo exacto de esa palabra.
- `logo()` y `mono`: logos en blanco y morado.
- `verified()`: nombre con insignia de verificado.
- `calflip`: el calendario.

## 6. Entrega
Cada video se entrega con tres cosas:
- el `*_final.mp4`;
- la portada en 4K y en 4:5, con fondo blanco y cuadrícula;
- la descripción para Instagram, TikTok y Shorts según `docs/REDES_SOCIALES.md`: máximo 5 hashtags, siempre con #DuplexDragon.

## 7. Para tener en cuenta
- Los scripts de videos viejos (`demo_evento.py`, `render_dia1*.py` y `render_vlog_monster.py`) todavía apuntan a canciones con rutas de la nube. Si se reusan, hay que cambiar `SONG` por un archivo de `audio/musica/`.
- La voz es Andrés (`OKVzBuEkwwiTZZFB3pCw`, modelo `eleven_v4`), acelerada a 1,1×. Ya viene configurada en `gen_voz.py`.
- Para revisar y transcribir audio, y para buscar en la web, se usan las herramientas de tu entorno.
