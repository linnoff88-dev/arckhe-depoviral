#!/usr/bin/env python3
"""montar.py <pasta-da-edição> <vídeo> [--quadros t1,t2]: roteiro.py + avatar/<vídeo>.mp4 + img/ → <vídeo>.mp4
Cada bloco 'nei' é recortado do avatar pelo tempo das palavras; cada 'clip' é trecho do ref/video.mp4 com o áudio original."""
import json, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent; RAIZ = R.parent; sys.path.insert(0, str(R))
import whisper
E = Path(sys.argv[1]).resolve(); V = sys.argv[2]; sys.path.insert(0, str(E))
import roteiro
VIDEOS = roteiro.VIDEOS
# quem deu o depoimento: cada edição declara o seu PESSOA; as edições antigas (Emily) usam o padrão
PESSOA = getattr(roteiro, "PESSOA", dict(nome="Emily Hong", data="09/12/2026"))
v = VIDEOS[V]; FPS = 30; REF = E / "ref/video.mp4" if (E / "ref/video.mp4").exists() else RAIZ / "ref/video.mp4"
DUB = E / f"dub-{V}" if (E / f"dub-{V}").exists() else E / "dub"   # dublagem por vídeo, quando a edição tem mais de um
AV = E / f"avatar/{V}.mp4"; Q = E / "quadros" / V
sh = lambda *a: subprocess.run([str(x) for x in a], check=True)

def alinhar(fala, pw, i0):
    """tempo de cada palavra do roteiro, casando com a transcrição a partir de i0 (as que faltam são interpoladas)."""
    import difflib
    W = fala.split(); a = [(" ".join(whisper.norm(w))) for w in W]; janela = pw[i0:i0 + len(W) * 2]
    b = [" ".join(whisper.norm(x["word"])) for x in janela]; T = [None] * len(W); ult = 0
    casou = 0
    for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(m.size):
            T[m.a + k] = (janela[m.b + k]["start"], janela[m.b + k]["end"]); ult = max(ult, m.b + k + 1); casou += 1
    if casou / len(W) < .85: sys.exit(f"REPROVOU: o avatar não fala o roteiro ({casou}/{len(W)}): {fala[:60]}")
    for k in range(len(W)):
        if T[k] is None:
            p = next((T[j][1] for j in range(k - 1, -1, -1) if T[j]), janela[0]["start"]); n = next((T[j][0] for j in range(k + 1, len(W)) if T[j]), p + .3); T[k] = (p, max(n, p + .05))
    return W, T, i0 + ult

pj = E / f"avatar/{V}.palavras.json"
if not pj.exists(): sh("python3", R / "palavras.py", AV, pj)
pw = json.loads(pj.read_text()); dav = whisper.dur(AV)
faixas = []
partes, i = [], 0
for b in v["blocos"]:
    if b["tipo"] == "nei": W, T, i = alinhar(b["fala"], pw, i); partes.append((W, T))
t, blocos, aud, k, kd = 0.0, [], [], 0, 0
for n, b in enumerate(v["blocos"]):
    d = Q / f"b{n}"; d.mkdir(parents=True, exist_ok=True)
    if b["tipo"] == "clip":
        ini, dur = b["ini"], b["fim"] - b["ini"]
        fx = b["foco"]; exp = str(fx) if not isinstance(fx, list) else "".join(f"if(lt(t,{y - ini:.3f}),{x}," for (_, x), (y, _) in zip(fx, fx[1:])) + str(fx[-1][1]) + ")" * (len(fx) - 1)
        vf = f"fps={FPS},crop=608:1080:'min(max(iw*({exp})-304,0),iw-608)':0,scale=1080:1920:flags=lanczos"; fonte = REF
        extra = dict(leg=[[round(t + x - ini, 3), y] for x, y in b["leg"]])
        if b.get("dub"):   # fala dublada: voz local por cima do original baixinho; a legenda sai do tempo da dublagem
            kd += 1; wav = DUB / f"seg_{kd:04d}.wav"; dp = json.loads((DUB / f"p{kd}.json").read_text()); dw = b["dub"].split()
            _, DT, _ = alinhar(b["dub"], dp, 0); dur = max(dur, whisper.dur(wav) + .5); lg, gr = [], []
            if b.get("frases"):   # quebra escrita no roteiro: cada frase entra na sua 1ª palavra
                if " ".join(b["frases"]) != " ".join(dw): sys.exit(f"REPROVOU: 'frases' não somam a dublagem: {b['dub'][:50]}")
                q = 0
                for fr in b["frases"]: lg.append([round(t + .25 + DT[q][0], 3), fr]); q += len(fr.split())
            for w, (a0, _) in [] if b.get("frases") else zip(dw, DT):
                if gr and (len(" ".join(x[1] for x in gr) + " " + w) > 30 or gr[-1][1][-1] in ".:"): lg.append([round(t + .25 + gr[0][0], 3), " ".join(x[1] for x in gr)]); gr = []
                gr.append((a0, w))
            if gr: lg.append([round(t + .25 + gr[0][0], 3), " ".join(x[1] for x in gr)])
            extra = dict(leg=lg, dub=True)
    else:
        W, T = partes[k]; ant = partes[k - 1][1][-1][1] if k else 0; prox = partes[k + 1][1][0][0] if k + 1 < len(partes) else dav
        ini = max(T[0][0] - .12, (ant + T[0][0]) / 2 if k else 0); fim = min(T[-1][1] + .22, (T[-1][1] + prox) / 2); dur = fim - ini; k += 1
        vf = f"fps={FPS},crop=1215:1080:352:0,scale=1080:960"; fonte = AV
        pos = [t + a - ini for a, _ in T]; fi = [t + z - ini for _, z in T]; nw = [" ".join(whisper.norm(w)) for w in W]
        vis = []
        for x in b["vis"]:
            alvo = whisper.norm(x["de"]) if x["de"] else []; m = 0 if not alvo else next((j for j in range(len(nw)) if " ".join(nw[j:j + len(alvo)]) == " ".join(alvo)), None)
            if m is None: sys.exit(f"REPROVOU: '{x['de']}' não está na fala do bloco {n}")
            vis.append({**x, "t": round(pos[m], 3) if m else round(t, 3)})
            if x["img"] not in ("relogio", "card") and x["img"][0] != "@":
                vis[-1]["src"] = f"file://{E}/img/{x['img']}.png"
                if not (E / f"img/{x['img']}.png").exists(): sys.exit(f"falta img/{x['img']}.png")
        op = next((pos[j] for j in range(len(nw)) if b.get("op") and " ".join(nw[j:]).startswith(" ".join(whisper.norm(b["op"])))), None)
        for a, z in zip(vis, vis[1:] + [None]):
            a["d"] = (z["t"] if z else t + dur) - a["t"]
            if a["d"] <= 0: sys.exit(f"visual fora de ordem: {a}")
            if a["img"][0] == "@":   # cena real muda do original; mais lenta se o trecho for mais curto que a fala
                i0, i1, fo, zm, yo = (list(map(float, a["img"][1:].split(","))) + [1, 0])[:5] if a["img"].count(",") < 3 else map(float, a["img"][1:].split(",")); dv = Q / f"b{n}v{len(str(a['t']))}_{int(i0 * 10)}"; dv.mkdir(exist_ok=True)
                k1 = max(1, a["d"] / (i1 - i0)); a["n"] = int(a["d"] * FPS) + 1
                if k1 > 2.2: print(f"aviso: cena {a['img']} esticada {k1:.1f}x")
                sh("ffmpeg", "-v", "error", "-y", "-ss", i0, "-t", min(i1 - i0, a["d"] + .1), "-i", REF, "-vf", f"setpts=PTS*{k1:.4f},framerate={FPS},crop={int(1215 / zm)}:{int(1080 / zm)}:'min(max(iw*{fo}-{607 / zm:.0f},0),iw-{int(1215 / zm)})':{yo:.0f},scale=1080:960,tpad=stop=-1:stop_mode=clone",
                   "-frames:v", a["n"], "-q:v", "2", dv / "%05d.jpg"); a["dir"] = f"file://{dv}/"
            a["op"] = op is not None and a["t"] >= op - .3
            if a["img"] == "relogio": a["vira"] = round(next(pos[j] for j in range(len(nw)) if pos[j] > a["t"] and nw[j] in whisper.norm("duas")) - a["t"], 3)
        # a fala diz "arckhe ponto club"; a legenda mostra arckhe
        for j in range(len(W) - 3, -1, -1):
            if nw[j:j + 3] == ["arckhe", "ponto", "club"]:
                W = W[:j] + ["arckhe" + W[j + 2][4:]] + W[j + 3:]; pos = pos[:j + 1] + pos[j + 3:]; fi = fi[:j] + fi[j + 2:]
        kar, g = [], []
        for j, w in enumerate(W):
            if g and len(" ".join([x[0] for x in g] + [w])) > 18: kar.append(dict(t0=g[0][1], t1=g[-1][2], p=g)); g = []   # cabe em 1 linha
            g.append([w, round(pos[j], 3), round(max(fi[j], pos[j + 1] if j + 1 < len(W) else fi[j]), 3)]); txt = " ".join(x[0] for x in g)
            if len(g) == 3 or len(txt) > 15 or w[-1] in ".,:?!" :
                kar.append(dict(t0=g[0][1], t1=g[-1][2], p=g)); g = []
        if g: kar.append(dict(t0=g[0][1], t1=g[-1][2], p=g))
        extra = dict(vis=vis, kar=kar)
    for bl, de, tx in v.get("faixas", []):
        if bl == n:
            al = whisper.norm(de)
            m = 0 if not de else next((j for j in range(len(nw)) if " ".join(nw[j:j + len(al)]) == " ".join(al)), None)
            if m is None: sys.exit(f"REPROVOU: faixa '{de}' não está na fala do bloco {n}")
            faixas.append([round(pos[m], 3) if de else round(t, 3), tx])
    nq = round(dur * FPS); dur = nq / FPS
    for x in d.glob("*.jpg"): x.unlink()
    sh("ffmpeg", "-v", "error", "-y", "-ss", f"{ini:.3f}", "-t", f"{dur + .1:.3f}", "-i", fonte, "-vf", vf, "-frames:v", nq, "-q:v", "2", d / "%05d.jpg")
    for j, (de, a, z, *fo) in enumerate(b.get("imagens", [])):   # imagem muda do próprio original, esticada até a próxima
        ate = fo[1] if len(fo) > 1 else b["imagens"][j + 1][0] if j + 1 < len(b["imagens"]) else ( b["foco"][2][0] if fo and isinstance(b["foco"], list) and b["fim"] > b["foco"][2][0] else b["fim"]); q0, q1 = round((de - ini) * FPS), min(nq, round((ate - ini) * FPS))
        sh("ffmpeg", "-v", "error", "-y", "-ss", a, "-t", z - a, "-i", REF, "-vf", f"setpts=PTS*{(ate - de) / (z - a):.4f},framerate={FPS},{f"crop=608:1080:iw*{fo[0]}-304:0,scale=1080:1920:flags=lanczos" if fo else vf.split(',', 1)[1]},tpad=stop=-1:stop_mode=clone",
           "-frames:v", q1 - q0, "-start_number", q0 + 1, "-q:v", "2", d / "%05d.jpg")
    if b.get("imagem_desde"):   # corte do original logo depois do começo da fala: segura o 1º quadro do plano novo
        c = round((b["imagem_desde"] - ini) * FPS) + 1
        for x in range(1, c): (d / f"{x:05d}.jpg").write_bytes((d / f"{round((b.get('capa_de', b['imagem_desde']) - ini) * FPS) + 1:05d}.jpg").read_bytes())
    if b.get("segura_de"):   # o original troca de plano antes de a frase acabar: segura o último quadro do plano
        c = round((b["segura_de"] - ini) * FPS)
        for x in range(c + 1, nq + 1): (d / f"{x:05d}.jpg").write_bytes((d / f"{c:05d}.jpg").read_bytes())
    feitos = len(list(d.glob("*.jpg"))); blocos.append(dict(tipo=b["tipo"], t0=round(t, 4), t1=round(t + dur, 4), n=feitos, dir=f"file://{d}/", **extra))
    aud.append((fonte, ini, dur, b["tipo"], (wav, b["fim"] - b["ini"]) if b.get("dub") else None)); t += dur
CAUDA = v.get("cauda", 3.5)
cena = dict(pessoa=PESSOA, faixas=faixas, dur=t + CAUDA, fps=FPS, blocos=blocos, manchete=v["manchete"], man_ate=max(4.0, 0), fim=v["fim"])
cj = Q / "cena.js"; cj.write_text("window.CENA=" + json.dumps(cena, ensure_ascii=False))
print(f"{V}: {t + CAUDA:.1f} s · trechos de {PESSOA['nome']} {sum(a[2] for a in aud if a[3] == 'clip'):.1f} s")
if "--quadros" in sys.argv:
    sh("node", R / "render.mjs", cj, E / f"quadros/{V}", sys.argv[sys.argv.index("--quadros") + 1]); sys.exit()
mudo = Q / "mudo.mp4"; sh("node", R / "render.mjs", cj, mudo)
# som: cada bloco nivelado a −16 LUFS; trilha baixa só debaixo do Nei e do cartão final (o trecho original fica como é)
ent, fl = [], []
for j, (f, a, d, tp, db) in enumerate(aud):
    ent += ["-ss", f"{a:.3f}", "-t", f"{d:.4f}", "-i", f]
    fl.append(f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=11,aresample=48000,afade=t=in:d=0.03,afade=t=out:st={d - .05:.3f}:d=0.05,apad,atrim=0:{d:.4f},asetpts=N/SR/TB[{'o' if db else 'a'}{j}]")
    if db:   # original a ~−18 dB da dublagem e mudo depois que ela termina a frase
        x = len(aud) + 1 + sum(1 for q in aud[:j] if q[4])
        fl.append(f"[o{j}]volume=0.11,afade=t=out:st={max(0, db[1] - .3):.3f}:d=0.3[ob{j}];[{x}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=11,aresample=48000,adelay=250:all=1,apad,atrim=0:{d:.4f}[dv{j}];[ob{j}][dv{j}]amix=inputs=2:duration=first:normalize=0,asetpts=N/SR/TB[a{j}]")
m = len(aud); liga = "+".join(f"between(t,{b['t0']},{b['t1']})" for b in blocos if b["tipo"] == "nei") + f"+gte(t,{t})"
fl.append("".join(f"[a{j}]" for j in range(m)) + f"concat=n={m}:v=0:a=1,apad=pad_dur={CAUDA}[voz]")
fl.append(f"[{m}:a]aresample=48000,aformat=channel_layouts=stereo,volume='0.10*min(1,{liga})':eval=frame,afade=t=out:st={t + CAUDA - 1.5:.2f}:d=1.5[tr]")
fl.append(f"[voz][tr]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.84,atrim=0:{t + CAUDA:.3f}[s]")
som = Q / "som.wav"; sh("ffmpeg", "-v", "error", "-y", *ent, "-stream_loop", "-1", "-i", RAIZ / "assets/trilha.mp3", *sum((["-i", q[4][0]] for q in aud if q[4]), []), "-filter_complex", ";".join(fl), "-map", "[s]", "-ar", "48000", som)
alvo = 46 * 8 * 1024 / (t + CAUDA) - 200
sh("ffmpeg", "-v", "error", "-y", "-i", mudo, "-i", som, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-maxrate", f"{min(6000, int(alvo * .8))}k", "-bufsize", "6000k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", E / f"{V}.mp4")
print("ok", E / f"{V}.mp4")
