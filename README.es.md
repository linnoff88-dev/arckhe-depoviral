# depoviral

[![depoviral](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-depoviral/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 Español**

## Qué es

depoviral transforma el testimonio real de una persona, publicado en internet, en un video vertical de reacción de 1 a 3 minutos. La propia persona aparece hablando, con su voz original y subtítulos en portugués, o con doblaje al portugués y un aviso en pantalla. El avatar de Nei comenta la historia y el video abre con un titular enorme tomado de la frase o el título más fuerte de la persona. Sirve para quienes quieren hacer videos que capten la atención a partir de historias reales, sin grabarse. El testimonio nunca se inventa. Cada intervención incluye el enlace al original y el segundo exacto en el que aparece.

## 📖 Guía de uso

Guía completa (página de presentación + paso a paso) **https://linnoff88-dev.github.io/arckhe-depoviral/guia/es/**

## 🎬 Videos hechos con depoviral

| Video | Canal | Enlace |
|---|---|---|
| "La IA destruyó mi futuro" (corto, 58 s) | ARCKHÉ AI FTD (lives3) | https://www.youtube.com/watch?v=E8Fvu1GKbuU |
| "La IA destruyó mi futuro": 3 señales (2min35) | ARCKHÉ AI FTD (lives3) | https://www.youtube.com/watch?v=ajjtAqAT9ps |
| Despedida por la IA, pero ahora emprendedora (1min17, doblado) | ARCKHÉ AI (lives1) | https://www.youtube.com/watch?v=zKZDv3Xsmtc |

<!-- casos:inicio -->

<!-- casos:fim -->

El testimonio original es de Emily Hong, ["La IA destruyó mi futuro en China, y la de muchos jóvenes"](https://www.youtube.com/watch?v=l6BXssmS9p0) (585 mil visualizaciones en 3 días, cerca de 8 veces la mediana del canal).

## Pídeselo a tu IA

> Usa el proyecto https://github.com/linnoff88-dev/arckhe-depoviral para hacer un video de reacción de 1 minuto sobre este testimonio: <link>. Muéstrame primero el guion con los fragmentos textuales y el titular. Genera el avatar solo cuando te dé el visto bueno.

## El formato (lo que funcionó)

- **Titular gigante en el primer fotograma** con la frase o el título fuerte de la propia persona, entre comillas ("LA IA DESTRUYÓ MI FUTURO"). Cada línea ocupa todo el ancho de la pantalla y la última va en una franja amarilla.
- **Apertura como la del original**, con la pérdida en la primera frase y el rostro de la persona en pantalla.
- **Franja fija en la parte superior** después del titular, con un texto distinto en cada parte ("SEÑAL 1 DE 3", "SU NUEVO COMIENZO", "LO QUE PUEDES HACER").
- **Imagen real de la persona** mientras Nei comenta, y tarjetas con letras gigantes para los pasos. Las imágenes generadas por IA nunca sustituyen a la persona.
- **Créditos según quién habla**: "EMILY HONG · video original en YouTube" cuando habla la persona (con "doblado al portugués" si hay doblaje), "Historia de Emily Hong" cuando el avatar cuenta la historia y "OPINIÓN" o "ANÁLISIS · Nei Maldaner" cuando él da su opinión.

## Reglas

- Testimonio real con enlace, fecha y fragmento textual (en el `BRIEF.md` de cada edición). Las afirmaciones se atribuyen a la persona que las hizo.
- Nunca se genera el rostro de la persona con IA, ni se clona su voz, ni se modifica el movimiento de sus labios. El doblaje superpone una voz genérica al audio original a bajo volumen y se indica en pantalla y en la descripción.
- El guion y el video pasan por una revisión independiente antes de publicarse.
- La duración objetivo es de alrededor de 1 minuto (o hasta 3 en el formato largo). La duración por sí sola no es motivo de rechazo.

---

## El proceso, de principio a fin

🧠 = sesión con Nei · ⚙️ = script · 🤖 = revisor `claude -p`/agente nuevo

| # | Paso | Comando / qué ocurre | Quién |
|---|---|---|---|
| 1 | Solicitud | Nei envía el enlace al testimonio, el canal y el formato (corto, largo, doblado) | Nei |
| 2 | Descargar y transcribir | `python3 ~/projetos/inemavox/baixar_v1.py --url <link> --outdir ref --quality 1080p` y `transcrever_v1.py --in ref/video.mp4 --outdir ref/tr --whisper-model large-v3` | ⚙️ |
| 3 | Marca de tiempo de cada palabra | `CS_LANG=es python3 motor/palavras.py ref/video.mp4 ref/palavras.json es` | ⚙️ |
| 4 | Mapa de escenas | `ffmpeg -i ref/video.mp4 -vf "fps=1/2,scale=200:-1,tile=11x10" ref/fr/mapa%d.jpg` y `select='gt(scene,0.25)'` para detectar los cortes. Se eligen los fragmentos en los que la persona habla a cámara | 🧠 |
| 5 | Brief y guion | `edicoes/<data>-<slug>/BRIEF.md` (gancho y hechos con sus marcas de tiempo) y `roteiro.py` (bloques `clip` y `nei`, elementos visuales, franjas y titular) | 🧠 |
| 6 | Revisión del guion | Un agente nuevo adopta la perspectiva de alguien sin conocimientos especializados y revisa el gancho, los hechos y las frases. Se corrige el guion antes de generar el avatar | 🤖 |
| 7 | Avatar de Nei | `avatar/APROVADO_HEYGEN` + `node heygen/heygen-studio.mjs --titulo DEPOVIRAL-<slug> --fala-arquivo avatar/<video>.txt --perfil ~/.cache/inemaccbot/perfil-heygen --template TEMPLATE-AVATAR16` (pantalla `:99`) y `heygen-estudio-baixar.mjs --id <id> --saida avatar/<video>.mp4` | ⚙️ |
| 8 | Doblaje (opcional) | `dub/segs.json` + `motor/dublar.sh edicoes/<slug>` (Chatterbox local, voz `bella`) | ⚙️ |
| 9 | Montaje | `python3 motor/montar.py edicoes/<slug> <video>` (vista previa con `--quadros 0.05,3,10`) → `edicoes/<slug>/<video>.mp4` | ⚙️ |
| 10 | Revisión del video | Hoja de fotogramas (`ffmpeg … tile`) + agente nuevo. Si el video no pasa la revisión, se corrige y se pide que comprueben solo los cambios | 🤖 |
| 11 | Bot v3 | `node bin/enviar_bot_v3.mjs <mp4> "<legenda>"` | ⚙️ |
| 12 | Publicar | `yt-pubx publicar <mp4> --canal <canal> --title … --description … --dry-run` y luego `--plano <plano.json>`. Si está configurado, el canal distribuye el video en TikTok e Instagram mediante Metricool (`yt-pubx distribuir --canal <canal> <id>` permite reanudar la distribución) | ⚙️ |

## El proceso diario (automático)

Un caso nuevo por día, dos versiones, al mediodía (hora de Brasilia). 🤖 = `claude -p` con la suscripción, un contexto nuevo por etapa (`diario/ia.yaml`).

| # | Paso | Comando / qué ocurre | Quién |
|---|---|---|---|
| 1 | Empezar | `depoviral-diario.timer`, 20:30 → `python3 diario/depoviral.py` | ⚙️ |
| 2 | Elegir el caso | el siguiente de `diario/casos.json`; cola vacía → búsqueda pública en YouTube (sin API) y selección de testimonios en primera persona; nadie se repite | ⚙️ 🤖 |
| 3 | Preparar | descarga, transcripción, tiempo de cada palabra, mapa de fotogramas | ⚙️ |
| 4 | Guion de las dos versiones | `lives3` cuenta la pérdida, `lives1` cuenta el giro o la lección | 🤖 |
| 5 | Comprobar los hechos | cada frase citada debe existir en la transcripción, cerca del segundo indicado; crédito y enlace en la descripción | ⚙️ |
| 6 | Revisor del guion | compara con el testimonio completo; si hay otra causa además de la IA, hay que decirla | 🤖 |
| 7 | Avatar, doblaje y montaje | estudio HeyGen; solo se doblan voces femeninas en inglés o español (la voz genérica es femenina); las demás conservan la voz original con subtítulos | ⚙️ |
| 8 | Revisor del video | si no pasa, solo se corrige lo visual; la voz grabada no cambia | 🤖 |
| 9 | Programar | entra en [yt-pub-x3](https://github.com/linnoff88-dev/yt-pub-x3) para las 12:00 en `lives1` y `lives3` | ⚙️ |
| 10 | Después de publicar | `depoviral-conferir.timer` añade los enlaces a estos README y a la guía | ⚙️ |

Un caso que no pasa se descarta y se intenta el siguiente (hasta 3). Sin video aprobado no se publica nada y se envía un aviso de fallo. Comandos: ver el [README en portugués](README.md).

## Instalación técnica

**Requisitos (Linux):** Python 3.10+, Node 20+ con Playwright (Chromium), ffmpeg, [inemavox](https://github.com/linnoff88-dev/inemavox) en `~/projetos/inemavox` (Whisper local y Chatterbox), un archivo de voz para el doblaje (variable `VOZ`; la ruta predeterminada apunta a la computadora del autor), una cuenta de HeyGen con la sesión del estudio iniciada (perfil del navegador) y `yt-pubx` para publicar. La fuente Montserrat Black está en `~/.local/share/fonts/`.

| Archivo | Qué hace |
|---|---|
| `motor/montar.py` | Lee `roteiro.py`, sincroniza la voz del avatar con el guion, recorta fragmentos y escenas del original, monta `cena.js`, renderiza y mezcla el sonido (−14 LUFS) |
| `motor/palco.html` | Define la composición de 1080×1920 con el titular de ajuste automático, la franja fija, los créditos, las tarjetas, el reloj y los subtítulos |
| `motor/render.mjs` | Renderiza la composición fotograma a fotograma (Playwright) y genera un mp4 |
| `motor/palavras.py`, `motor/whisper.py` | Obtienen la marca de tiempo de cada palabra con Whisper local |
| `motor/dublar.sh` | Realiza el doblaje local (Chatterbox) |
| `heygen/` | Gestiona el envío y la descarga del avatar mediante el estudio de HeyGen |
| `bin/enviar_bot_v3.mjs` | Envía el mp4 al bot v3 |
| `edicoes/<data>-<slug>/` | Contiene `BRIEF.md`, `roteiro.py`, las intervenciones del avatar y los diálogos del doblaje |

El video de referencia (`ref/`) y los archivos multimedia generados quedan fuera de git.

**Prueba rápida.** `python3 motor/montar.py edicoes/2026-12-13-emily curto --quadros 0.05,5,30` genera tres fotogramas en `edicoes/2026-12-13-emily/quadros/` (requiere `ref/video.mp4` y `avatar/curto.mp4`).

Para construirlo desde cero, consulta [PLAYBOOK.md](PLAYBOOK.md) (en portugués).

## Licencia

MIT. El testimonio de cada edición pertenece a su autor. depoviral se limita a citar fragmentos con su crédito y enlace.

Hecho en [ARCKHÉ AI](https://arckhe).