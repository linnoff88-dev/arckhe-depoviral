# depoviral

[![depoviral](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-depoviral/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 English · 🇪🇸 [Español](README.es.md)**

## What it is

depoviral turns a real person’s story shared online into a vertical reaction video that runs from 1 to 3 minutes. The person appears on screen, either speaking in their original voice with Portuguese subtitles or dubbed in Portuguese with an on-screen notice. Nei’s avatar comments on the story, and the video opens with a huge headline taken from the person’s strongest line or title. It’s for anyone who wants to make engaging videos based on real stories without filming themselves. The testimonial is never made up: every quote comes with a link and a timestamp so viewers can find it in the original.

## 📖 User guide

Full guide (landing page and step-by-step instructions): **https://linnoff88-dev.github.io/arckhe-depoviral/guia/en/**

## 🎬 Videos made with depoviral

| Video | Channel | Link |
|---|---|---|
| "AI destroyed my future" (short, 58 s) | ARCKHÉ AI FTD (lives3) | https://www.youtube.com/watch?v=E8Fvu1GKbuU |
| "AI destroyed my future": 3 signs (2 min 35 s) | ARCKHÉ AI FTD (lives3) | https://www.youtube.com/watch?v=ajjtAqAT9ps |
| Fired by AI, but now an entrepreneur (1 min 17 s, dubbed) | ARCKHÉ AI (lives1) | https://www.youtube.com/watch?v=zKZDv3Xsmtc |

<!-- casos:inicio -->

<!-- casos:fim -->

Original story by Emily Hong, ["La IA destruyó mi futuro en China, y la de muchos jóvenes"](https://www.youtube.com/watch?v=l6BXssmS9p0) (585,000 views in 3 days, about 8 times the channel’s median view count).

## Ask your AI

> Use the project at https://github.com/linnoff88-dev/arckhe-depoviral to make a 1-minute reaction video about this story: <link>. Show me the script with the verbatim excerpts and the headline first, and wait for my approval before generating the avatar.

## The format (what worked)

- **Giant headline on the first frame** with the person’s own strong line or title in quotation marks ("AI DESTROYED MY FUTURE"). Each line spans the width of the screen, and the last line sits on a yellow banner.
- **An opening that follows the original** shows the person’s face as they describe the loss in the first sentence.
- **A fixed banner at the top** appears after the headline and changes with each segment ("SIGN 1 OF 3", "HER FRESH START", "WHAT YOU CAN DO").
- **Real footage of the person** plays while Nei comments, and cards with oversized text show the steps. Only real footage is used to show the person.
- **Credits match who’s speaking**: "EMILY HONG · original video on YouTube" when the person speaks (with "dubbed in Portuguese" if the video is dubbed), "Emily Hong’s story" when the avatar tells the story, and "OPINION" or "ANALYSIS · Nei Maldaner" when he gives his opinion.

## Safeguards

- Use a real story and record the link, date, and verbatim excerpt in each edition’s `BRIEF.md`. Attribute the person’s claims to them.
- Never use AI to recreate the person’s face, clone their voice, or alter their lip movements. For dubbing, layer a generic voice over the original at low volume and disclose the dub on screen and in the description.
- Have an independent reviewer check the script and the video before publication.
- Aim for around 1 minute (or up to 3 for the longer format). Duration alone is no reason to reject a video.

---

## The process, from start to finish

🧠 = session with Nei · ⚙️ = script · 🤖 = `claude -p` reviewer or fresh agent

| # | Step | Command / what happens | Who |
|---|---|---|---|
| 1 | Request | Nei sends the link to the original story, the channel, and the format (short, long, or dubbed) | Nei |
| 2 | Download and transcribe | `python3 ~/projetos/inemavox/baixar_v1.py --url <link> --outdir ref --quality 1080p` and `transcrever_v1.py --in ref/video.mp4 --outdir ref/tr --whisper-model large-v3` | ⚙️ |
| 3 | Word-level timestamps | `CS_LANG=es python3 motor/palavras.py ref/video.mp4 ref/palavras.json es` | ⚙️ |
| 4 | Scene map | `ffmpeg -i ref/video.mp4 -vf "fps=1/2,scale=200:-1,tile=11x10" ref/fr/mapa%d.jpg` and `select='gt(scene,0.25)'` to detect cuts. Choose excerpts where the person speaks to the camera. | 🧠 |
| 5 | Brief and script | `edicoes/<data>-<slug>/BRIEF.md` (hook and timestamped facts) and `roteiro.py` (`clip` and `nei` blocks, visuals, banners, and headline) | 🧠 |
| 6 | Script review | A fresh agent reviewing as a general audience member checks the hook, facts, and wording. Make corrections before generating the avatar. | 🤖 |
| 7 | Nei’s avatar | `avatar/APROVADO_HEYGEN` + `node heygen/heygen-studio.mjs --titulo DEPOVIRAL-<slug> --fala-arquivo avatar/<video>.txt --perfil ~/.cache/inemaccbot/perfil-heygen --template TEMPLATE-AVATAR16` (display `:99`) and `heygen-estudio-baixar.mjs --id <id> --saida avatar/<video>.mp4` | ⚙️ |
| 8 | Dubbing (optional) | `dub/segs.json` + `motor/dublar.sh edicoes/<slug>` (local Chatterbox, `bella` voice) | ⚙️ |
| 9 | Editing | `python3 motor/montar.py edicoes/<slug> <video>` (preview: `--quadros 0.05,3,10`) → `edicoes/<slug>/<video>.mp4` | ⚙️ |
| 10 | Video review | Frame contact sheet (`ffmpeg … tile`) + fresh agent. If the video fails review, fix the issues and ask the reviewer to check only the corrections. | 🤖 |
| 11 | Bot v3 | `node bin/enviar_bot_v3.mjs <mp4> "<legenda>"` | ⚙️ |
| 12 | Publish | `yt-pubx publicar <mp4> --canal <canal> --title … --description … --dry-run`, then `--plano <plano.json>`. If configured, the channel distributes the video to TikTok/Instagram via Metricool (`yt-pubx distribuir --canal <canal> <id>` resumes distribution). | ⚙️ |

## The daily process (automatic)

One new case per day, two versions, at noon (Brasília time). 🤖 = `claude -p` on the subscription, a fresh context per step (`diario/ia.yaml`).

| # | Step | Command / what happens | Who |
|---|---|---|---|
| 1 | Start | `depoviral-diario.timer`, 20:30 → `python3 diario/depoviral.py` | ⚙️ |
| 2 | Pick the case | next in `diario/casos.json`; empty queue → public YouTube search (no API) and selection of first-person testimonials; nobody is repeated | ⚙️ 🤖 |
| 3 | Prepare | download, transcript, word timing, frame map | ⚙️ |
| 4 | Script for both versions | `lives3` tells the loss, `lives1` tells the turnaround or the lesson | 🤖 |
| 5 | Check the facts | every quoted line must exist in the transcript near the stated second; credit and link in the description | ⚙️ |
| 6 | Script reviewer | compares with the whole testimonial; any cause other than AI must be mentioned | 🤖 |
| 7 | Avatar, dubbing, editing | HeyGen studio; only female voices in English or Spanish are dubbed (the generic voice is female); the others keep the original voice with subtitles | ⚙️ |
| 8 | Video reviewer | if it fails, only the visuals are corrected; the recorded speech does not change | 🤖 |
| 9 | Schedule | goes to [yt-pub-x3](https://github.com/linnoff88-dev/yt-pub-x3) for 12:00 on `lives1` and `lives3` | ⚙️ |
| 10 | After publishing | `depoviral-conferir.timer` adds the links to these READMEs and to the guide | ⚙️ |

A case that fails is discarded and the next one is tried (up to 3). With no approved video, nothing is published and a failure alert is sent. Commands: see the [Portuguese README](README.md).

## Technical setup

**Prerequisites (Linux):** Python 3.10+, Node 20+ with Playwright (Chromium), ffmpeg, [inemavox](https://github.com/linnoff88-dev/inemavox) in `~/projetos/inemavox` (local Whisper and Chatterbox), a voice file for dubbing (set with `VOZ`, which defaults to a path on the author’s computer), a browser profile signed in to HeyGen Studio, and `yt-pubx` for publishing. The Montserrat Black font is in `~/.local/share/fonts/`.

| File | What it does |
|---|---|
| `motor/montar.py` | Reads `roteiro.py`, aligns the avatar’s speech with the script, cuts excerpts and scenes from the original, builds `cena.js`, renders the video, and mixes the audio (−14 LUFS) |
| `motor/palco.html` | Defines the 1080×1920 layout with an auto-fitting headline, fixed banner, credits, cards, timer, and subtitles |
| `motor/render.mjs` | Renders the layout frame by frame to MP4 using Playwright |
| `motor/palavras.py`, `motor/whisper.py` | Generate word-level timestamps using local Whisper |
| `motor/dublar.sh` | Dubs the video locally using Chatterbox |
| `heygen/` | Submits and downloads avatar videos through HeyGen Studio |
| `bin/enviar_bot_v3.mjs` | Sends the MP4 to bot v3 |
| `edicoes/<data>-<slug>/` | Contains `BRIEF.md`, `roteiro.py`, and the lines for the avatar and the dub |

The reference video (`ref/`) and generated media stay outside Git.

**Quick test:** `python3 motor/montar.py edicoes/2026-12-13-emily curto --quadros 0.05,5,30` generates three frames in `edicoes/2026-12-13-emily/quadros/` (requires `ref/video.mp4` and `avatar/curto.mp4`).

Build from scratch: [PLAYBOOK.md](PLAYBOOK.md) (in Portuguese).

## License

MIT. The original story in each edition belongs to its creator. depoviral quotes excerpts with attribution and a link to the source.

Made at [ARCKHÉ AI](https://arckhe).