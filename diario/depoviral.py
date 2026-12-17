#!/usr/bin/env python3
"""depoviral diário (Nei, 17/12/2026): um caso real por dia de quem perdeu o trabalho para a IA, em duas versões,
uma no lives1 e outra no lives3, marcadas no x3 para o meio-dia.

  depoviral.py                 o timer chama este: produz o caso do próximo meio-dia sem vídeo
  depoviral.py --caso ID       produz (ou retoma) esse caso do YouTube
  depoviral.py --conferir      o que o x3 publicou entra nos READMEs (commit + push)
  depoviral.py --buscar        só mostra o que a busca traz hoje (não grava)
  depoviral.py --status        estado de cada caso
  --sem-fila                   para antes de pôr no x3 (ensaio)

Estado em casos.json. Cada passo pronto deixa arquivo na edição; retomar pula o que já existe. O avatar nunca é
reenviado sem id. Nada passou pelo revisor = nada publica, e o v3 recebe "Falhou".
"""
import difflib, fcntl, hashlib, importlib.util, json, os, re, shutil, sqlite3, subprocess, sys, unicodedata, urllib.parse, urllib.request
from datetime import datetime, timedelta
from pathlib import Path

AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parent; P = Path.home() / "projetos"
sys.path[:0] = [str(AQUI), str(RAIZ / "motor")]
import whisper

CASOS = AQUI / "casos.json"; LOG = AQUI / "diario.log"
VOX, SCR = P / "inemavox", P / "wifi/scripts"
X3, X3_DB = P / "yt-pub-x3/yt-pub-x3", P / "yt-pub-x3/data/x3.db"
HEYGEN = P / "explicavideos/engine"
CANAIS = {"lives3": "ARCKHÉ AI FTD", "lives1": "ARCKHÉ AI"}
UNIDADE = "depoviral-diario"; HORA = "12:00"
MAX_CASOS = 3; MAX_TENT = 3; MAX_REV = 2; MAX_DUR = 175
CAR_S = 18.0          # caracteres por segundo da voz do Nei, para estimar antes do avatar
IDIOMAS = {"pt", "en", "es"}
BUSCAS = ["I lost my job to AI my story", "AI took my job", "I was replaced by AI", "laid off because of AI my story",
          "AI took my job translator", "AI took my job illustrator", "AI took my job copywriter", "voice actor replaced by AI my story",
          "customer service replaced by AI my story", "graphic designer lost job to AI", "software engineer laid off AI my story",
          "fui demitido por causa da inteligência artificial", "a IA tirou meu emprego", "perdi meu emprego para a IA",
          "fui substituído pela inteligência artificial", "me despidieron por la inteligencia artificial",
          "la IA me quitó el trabajo", "perdí mi trabajo por la IA"]


def log(m):
    print(m, flush=True)
    with open(LOG, "a") as f: f.write(f"{datetime.now():%F %H:%M:%S} {m}\n")


def avisa(m): subprocess.run(["bash", str(SCR / "avisa-v3.sh"), m], timeout=60, capture_output=True)
def ler(): return json.loads(CASOS.read_text()) if CASOS.exists() else {}


def grava(vid, **k):
    d = ler(); d.setdefault(vid, {}).update(k)
    tmp = CASOS.with_suffix(".tmp"); tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n"); tmp.replace(CASOS)
    return d[vid]


def sh(*a, cwd=None, timeout=7200, saida=None, env=None):
    r = subprocess.run([str(x) for x in a], cwd=cwd, timeout=timeout, capture_output=True, text=True, env=env)
    if saida: Path(saida).write_text(r.stdout + r.stderr)
    if r.returncode: raise RuntimeError(f"{Path(str(a[0])).name} {Path(str(a[1])).name if len(a) > 1 else ''} saiu {r.returncode}: {(r.stderr or r.stdout).strip()[-300:]}")
    return r.stdout


def vaga(classe, *a, **k): return sh(SCR / "fila-vaga", classe, "depoviral", "--", *a, **k)


def ia(etapa, pedido, agente=False):
    from ia_motor import executar
    return executar(etapa, pedido, RAIZ, agente=agente)


def do_json(txt):
    m = re.search(r"\{.*\}", txt, re.S)
    if not m: raise RuntimeError(f"resposta sem JSON: {txt[:200]}")
    return json.loads(m.group(0))


def prompt(nome, **k):
    t = (AQUI / f"prompts/{nome}.md").read_text()
    for a, b in k.items(): t = t.replace("{{" + a + "}}", str(b))
    falta = re.findall(r"\{\{\w+\}\}", t)
    if falta: raise RuntimeError(f"prompt {nome}: faltou {falta}")
    return t


# ---------- busca ----------
def _anda(o):
    if isinstance(o, dict):
        if "videoRenderer" in o: yield o["videoRenderer"]
        for v in o.values(): yield from _anda(v)
    elif isinstance(o, list):
        for v in o: yield from _anda(v)


def _t(x): return (x or {}).get("simpleText") or "".join(r.get("text", "") for r in (x or {}).get("runs", []))
def _seg(s):
    n = 0
    for p in s.split(":"): n = n * 60 + int(p or 0)
    return n


def pagina(url):
    r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/130 Safari/537.36", "Cookie": "SOCS=CAI", "Accept-Language": "en"})
    return urllib.request.urlopen(r, timeout=30).read().decode()


def buscar():
    """Página pública de resultados do YouTube, sem API. Lista vazia é falha, nunca 'sem caso novo'."""
    achados, erros = {}, 0
    for q in BUSCAS:
        try:
            h = pagina("https://www.youtube.com/results?" + urllib.parse.urlencode({"search_query": q, "hl": "en", "gl": "US"}))
            m = re.search(r"var ytInitialData = (\{.*?\});</script>", h, re.S)
            for v in _anda(json.loads(m.group(1))):
                views = int(re.sub(r"\D", "", _t(v.get("viewCountText"))) or 0); dur = _t(v.get("lengthText"))
                if re.fullmatch(r"[\d:]+", dur or ""):
                    achados[v["videoId"]] = dict(id=v["videoId"], titulo=_t(v.get("title")), canal=_t(v.get("ownerText")), views=views, dur=_seg(dur), publicado=_t(v.get("publishedTimeText")))
        except Exception as e:
            erros += 1; log(f"busca '{q}': {e}")
    if not achados: raise RuntimeError(f"a busca do YouTube não trouxe nada ({erros} de {len(BUSCAS)} com erro)")
    return achados


def candidatos(achados, casos):
    """Filtro que não precisa de IA: duração, público e pessoa ainda não usada."""
    usados = {c.get("canal", "").lower() for c in casos.values()}
    velho = lambda p: bool(re.match(r"(?:[3-9]|\d\d) years?|(?:[3-9]|\d\d)y ", p))
    ok = [v for v in achados.values() if v["id"] not in casos and v["canal"].lower() not in usados and "arckhe" not in v["canal"].lower()
          and 180 <= v["dur"] <= 1800 and v["views"] >= 15000 and not velho(v["publicado"])]
    eu = re.compile(r"\b(i|my|me|i'm|fui|meu|minha|perdi|perd[ií]|mi|am[ií])\b", re.I)   # título em 1ª pessoa na frente: canal grande de análise não ocupa a lista
    return sorted(ok, key=lambda v: (not eu.search(v["titulo"]), -v["views"]))[:60]


def novos():
    c = candidatos(buscar(), ler())
    if not c: return []
    r = do_json(ia("escolha", prompt("escolha", LISTA=json.dumps(c, ensure_ascii=False))))
    por = {v["id"]: v for v in c}; saida = []
    for x in r.get("escolhidos", [])[:5]:
        if x.get("id") in por:
            v = por[x["id"]]
            grava(v["id"], estado="fila", titulo=v["titulo"], canal=v["canal"], views=v["views"], url=f"https://www.youtube.com/watch?v={v['id']}", nota=x.get("motivo", ""), achado_em=f"{datetime.now():%F}")
            saida.append(v["id"])
    return saida


# ---------- edição ----------
def edicao(vid):
    c = ler().get(vid, {})
    if not c.get("edicao"):
        c = grava(vid, edicao=f"{datetime.now():%Y-%m-%d}-{re.sub(r'[^a-z0-9]+', '-', ' '.join(whisper.norm(c.get('canal') or vid))).strip('-')[:24] or vid.lower()}")
    e = RAIZ / "edicoes" / c["edicao"]; e.mkdir(parents=True, exist_ok=True)
    return e


def preparar(vid, e):
    ref = e / "ref"; ref.mkdir(exist_ok=True); url = f"https://www.youtube.com/watch?v={vid}"
    if not (ref / "info.json").exists():
        h = pagina(url + "&hl=en"); j = json.JSONDecoder().raw_decode(h[h.index("ytInitialPlayerResponse = ") + 26:])[0]
        v = j["videoDetails"]; m = j.get("microformat", {}).get("playerMicroformatRenderer", {})
        (ref / "info.json").write_text(json.dumps(dict(id=vid, url=url, titulo=v["title"], canal=v["author"], views=v.get("viewCount", ""), data=(m.get("publishDate") or "")[:10], descricao=v.get("shortDescription", "")[:3000]), ensure_ascii=False, indent=1))
    if not (ref / "video.mp4").exists():
        bx = ref / "baixado"; erro = None
        for q in ("1080p", "720p", "best"):   # o YouTube às vezes nega um formato (403) e aceita outro
            try: sh("python3", "baixar_v1.py", "--url", url, "--outdir", bx, "--quality", q, cwd=VOX, timeout=2400); break
            except Exception as x: erro = x
        else: raise RuntimeError(f"não baixou: {erro}")
        w, h = map(int, sh("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", bx / "video.mp4").strip().split("x")[:2])
        if h > w: raise Descarte("vídeo de origem em pé: o motor precisa de 16:9")
        if (w, h) == (1920, 1080): shutil.move(bx / "video.mp4", ref / "video.mp4")
        else:   # o motor corta sempre de 1920x1080
            vaga("render", "ffmpeg", "-v", "error", "-y", "-i", bx / "video.mp4", "-vf", "scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,setsar=1", "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-c:a", "copy", ref / "tmp.mp4")
            (ref / "tmp.mp4").rename(ref / "video.mp4")
        shutil.rmtree(bx, ignore_errors=True)
    if not (ref / "tr/transcript.txt").exists():
        vaga("gpu", "python3", VOX / "transcrever_v1.py", "--in", ref / "video.mp4", "--outdir", ref / "tr", "--whisper-model", "large-v3", cwd=VOX, saida=ref / "tr.log")
    lang = (re.findall(r"idioma: (\w\w)", (ref / "tr.log").read_text()) or [""])[-1]   # o inemavox só diz o idioma no log
    if lang not in IDIOMAS: raise Descarte(f"idioma {lang}: só português, inglês e espanhol")
    if len((ref / "tr/transcript.txt").read_text().split()) < 250: raise Descarte("quase sem fala")
    if not (ref / "palavras.json").exists():
        vaga("gpu", "python3", RAIZ / "motor/palavras.py", ref / "video.mp4", ref / "palavras.json", lang, env=dict(os.environ, CS_LANG=lang))
    if not (ref / "cortes.txt").exists():
        fr = ref / "fr"; fr.mkdir(exist_ok=True); d = whisper.dur(ref / "video.mp4")
        for i in range(int(d // 120) + 1):   # uma folha por 2 min, um quadro a cada 4 s, com o segundo escrito
            sh("ffmpeg", "-v", "error", "-y", "-ss", i * 120, "-t", 120, "-i", ref / "video.mp4", "-vf", f"fps=1/4,scale=320:-2,drawtext=text='%{{eif\\:n*4+{i * 120}\\:d}}':fontsize=30:fontcolor=yellow:box=1:boxcolor=black,tile=6x5", "-frames:v", 1, fr / f"mapa{i:02d}.jpg")
        r = subprocess.run(["ffmpeg", "-i", str(ref / "video.mp4"), "-vf", "scale=320:-2,select='gt(scene,0.25)',showinfo", "-an", "-f", "null", "-"], capture_output=True, text=True, timeout=3600)
        (ref / "cortes.txt").write_text(" ".join(re.findall(r"pts_time:([0-9.]+)", r.stderr)))
    return lang


class Descarte(Exception):
    """Caso que não serve (não é depoimento, sem fala, formato). Vai para o próximo, sem nova tentativa."""


def roteiro(e):
    s = importlib.util.spec_from_file_location(f"rot_{abs(hash(str(e)))}", e / "roteiro.py"); m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m); return m


def falas(v): return [b["fala"] for b in v["blocos"] if b["tipo"] == "nei"]
def digital(e): return hashlib.sha256(json.dumps({k: [falas(v), [b.get("dub") for b in v["blocos"]]] for k, v in roteiro(e).VIDEOS.items()}, ensure_ascii=False).encode()).hexdigest()


def dito(literal, seg, pw, folga=15):
    """A fala citada existe na transcrição perto daquele segundo? (85% das palavras, em ordem)"""
    a = whisper.norm(literal); b = [w for x in pw if seg - folga <= x["start"] <= seg + folga + len(a) for w in whisper.norm(x["word"])]
    if not a: return False
    return sum(m.size for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()) / len(a) >= .85


def validar(e):
    """Tudo que dá para provar sem opinião, antes do revisor e do avatar."""
    er = []
    for f in ("BRIEF.md", "roteiro.py", "fatos.json", "pub.json"):
        if not (e / f).exists(): er.append(f"falta {f}")
    if er: return er
    try:
        m = roteiro(e); V = m.VIDEOS; pe = m.PESSOA; fatos = json.loads((e / "fatos.json").read_text()); pub = json.loads((e / "pub.json").read_text())
    except Exception as x: return [f"não abre: {type(x).__name__}: {x}"]
    info = json.loads((e / "ref/info.json").read_text()); pw = json.loads((e / "ref/palavras.json").read_text()); dv = whisper.dur(e / "ref/video.mp4")
    if set(V) != set(CANAIS): return [f"VIDEOS tem de ter {sorted(CANAIS)}, tem {sorted(V)}"]
    for k in ("nome", "data"):
        if not pe.get(k): er.append(f"PESSOA sem {k}")
    if not fatos: er.append("fatos.json vazio")
    for f in fatos:
        if not dito(f.get("literal", ""), float(f.get("seg", -99)), pw): er.append(f"fatos: a fala não está na transcrição perto de {f.get('seg')} s: {f.get('literal', '')[:80]}")
    if not any(f.get("uso") == "manchete" for f in fatos): er.append("fatos.json: falta a fala que sustenta a manchete (uso: manchete)")
    for n, v in V.items():
        est = 4.0
        if not v.get("manchete") or len(v["manchete"]) > 4: er.append(f"{n}: manchete de 1 a 4 linhas")
        if "arckhe" not in v.get("fim", ""): er.append(f"{n}: cartão final sem arckhe")
        if v["blocos"][0]["tipo"] != "clip": er.append(f"{n}: abre com a pessoa falando (clip)")
        for i, b in enumerate(v["blocos"]):
            if b["tipo"] == "clip":
                d = b["fim"] - b["ini"]; est += d
                if not (1.5 <= d <= 20 and 0 <= b["ini"] and b["fim"] <= dv): er.append(f"{n} bloco {i}: trecho {b['ini']}–{b['fim']} inválido (1,5 a 20 s, dentro de {dv:.0f} s)")
                if not any(b["ini"] - 3 <= float(f["seg"]) <= b["fim"] + 1 for f in fatos): er.append(f"{n} bloco {i}: trecho sem a fala literal em fatos.json")
                if not b.get("dub") and not b.get("leg"): er.append(f"{n} bloco {i}: trecho sem legenda")
                if b.get("dub") and " ".join(b.get("frases", [])) != " ".join(b["dub"].split()): er.append(f"{n} bloco {i}: 'frases' não somam 'dub'")
                for x in b.get("imagens", []):
                    if not 0 <= x[1] < x[2] <= dv: er.append(f"{n} bloco {i}: imagem {x} fora do vídeo")
                continue
            est += len(b["fala"]) / CAR_S; nw = whisper.norm(b["fala"]); pos = -1
            if not b.get("vis") or b["vis"][0]["de"]: er.append(f"{n} bloco {i}: o 1º visual começa com \"\"")
            for x in b.get("vis", []):
                al = whisper.norm(x["de"])
                j = 0 if not al else next((j for j in range(len(nw)) if nw[j:j + len(al)] == al), -1)
                if j < 0: er.append(f"{n} bloco {i}: '{x['de']}' não está na fala")
                elif j <= pos: er.append(f"{n} bloco {i}: visual '{x['de']}' fora de ordem")
                pos = max(pos, j)
                if x["img"][0] == "@":
                    q = list(map(float, x["img"][1:].split(",")))
                    if len(q) not in (3, 5) or not 0 <= q[0] < q[1] <= dv or not 0 <= q[2] <= 1: er.append(f"{n} bloco {i}: cena {x['img']} inválida")
                elif x["img"] != "card": er.append(f"{n} bloco {i}: visual '{x['img']}' não pode (só cena real '@' ou 'card')")
                elif not x["txt"]: er.append(f"{n} bloco {i}: card sem texto")
            if b.get("op") and not " ".join(nw).count(" ".join(whisper.norm(b["op"]))): er.append(f"{n} bloco {i}: op '{b['op']}' não está na fala")
        for bl, de, _ in v.get("faixas", []):
            if not 0 <= bl < len(v["blocos"]): er.append(f"{n}: faixa no bloco {bl}, que não existe")
            elif de and (v["blocos"][bl]["tipo"] != "nei" or " ".join(whisper.norm(de)) not in " ".join(whisper.norm(v["blocos"][bl]["fala"]))): er.append(f"{n}: faixa '{de}' não está na fala do bloco {bl}")
        if not 40 <= est <= MAX_DUR - 10: er.append(f"{n}: duração estimada {est:.0f} s (alvo 55 a 110; teto {MAX_DUR - 10})")
        x = pub.get(n, {}); ds = x.get("descricao", "")
        if not 15 <= len(x.get("titulo", "")) <= 95: er.append(f"{n}: título do YouTube de 15 a 95 caracteres")
        for q, oq in ((info["url"], "o link do vídeo original"), ("https://arckhe", "https://arckhe"), (info["canal"], "o nome do canal original")):
            if q not in ds: er.append(f"{n}: a descrição não traz {oq}")
        if any(b.get("dub") for b in v["blocos"]) and "voz gerada por computador" not in ds: er.append(f"{n}: dublado sem o aviso 'voz gerada por computador' na descrição")
    if not er and " ".join(falas(V["lives1"])) == " ".join(falas(V["lives3"])): er.append("as duas versões têm a mesma fala")
    if not er and pub["lives1"]["titulo"] == pub["lives3"]["titulo"]: er.append("as duas versões têm o mesmo título")
    return er


def revisar(qual, e, escopo, **k):
    """Contexto novo a cada chamada. Devolve a lista de defeitos (vazia = aprovado) e registra a nota."""
    r = do_json(ia("revisor", prompt(qual, EDICAO=e, **k), agente=True)); arq = e / "rev"; arq.mkdir(exist_ok=True)
    (arq / f"{escopo}-{datetime.now():%H%M%S}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    ok = r.get("veredito") == "aprovado"
    a = ["python3", SCR / "revisor-nota.py", "registra", "--fluxo", "depoviral", "--item", e.name, "--escopo", escopo, "--quem", "revisor", "--veredito", "aprovado" if ok else "reprovado", "--nota", r.get("nota", 0), "--motivo", ("; ".join(r.get("defeitos", [])) or "sem defeitos")[:200]]
    subprocess.run([str(x) for x in a], capture_output=True, timeout=60)
    log(f"revisor {escopo}: {r.get('veredito')} {r.get('nota')}")
    return [] if ok else (r.get("defeitos") or ["reprovado sem dizer o defeito"])


def escrever(vid, e, lang):
    if (e / "roteiro.ok").exists() and (e / "roteiro.ok").read_text() == digital(e): return
    c = ler()[vid]; erros = validar(e) if (e / "roteiro.py").exists() else ["primeira versão"]; reprov = 0
    for volta in range(7):
        if erros:
            cor = "" if erros == ["primeira versão"] else "## CORRIJA SÓ ISTO (o resto já passou)\n\n" + "\n".join(f"- {x}" for x in erros)
            log(f"roteiro: volta {volta + 1}{' · ' + str(len(erros)) + ' a corrigir' if cor else ''}")
            ia("roteiro", prompt("roteiro", EDICAO=e, NOTA=c.get("nota") or "nenhuma", IDIOMA=lang, CORRECAO=cor), agente=True)
            if (e / "descarte.json").exists(): raise Descarte(json.loads((e / "descarte.json").read_text()).get("motivo", "não serve"))
            erros = validar(e)
            if erros: continue
        erros = revisar("revisor-roteiro", e, "roteiro")
        if not erros: (e / "roteiro.ok").write_text(digital(e)); return
        reprov += 1
        if reprov > MAX_REV: break
    raise Descarte(f"roteiro não passou: {'; '.join(erros)[:300]}")


def avatar(e, n):
    a = e / "avatar"; a.mkdir(exist_ok=True); mp4, idf, lg = a / f"{n}.mp4", a / f"{n}.id", a / f"{n}.envio.log"
    if mp4.exists(): return
    fala = " ".join(" ".join(falas(roteiro(e).VIDEOS[n])).split()); (a / f"{n}.txt").write_text(fala)
    if not (a / "APROVADO_HEYGEN").exists():
        (a / "APROVADO_HEYGEN").write_text('Estúdio HeyGen (assinatura), regra do CLAUDE.md global de 12/11/2026. Pedido do Nei em 17/12/2026: "pode fazer duas versoes de cada uma no lives1 e no lives3 (...) cada dia pegar um caso novo e publicar ao meio dia".\n')
    if not idf.exists():
        if lg.exists(): raise Travado(f"avatar {n}: já houve um envio sem id ({lg}); olhe Projetos no estúdio antes de reenviar")
        log(f"avatar {n}: {len(fala)} caracteres ao estúdio")
        r = subprocess.run(["node", str(HEYGEN / "heygen-studio.mjs"), "--titulo", f"DEPOVIRAL-{e.name}-{n}", "--fala-arquivo", str(a / f"{n}.txt"), "--perfil", str(Path.home() / ".cache/inemaccbot/perfil-heygen"), "--template", "TEMPLATE-AVATAR16"],
                           cwd=HEYGEN.parent, capture_output=True, text=True, timeout=12000, env=dict(os.environ, DISPLAY=os.environ.get("DISPLAY") or ":99"))
        lg.write_text(r.stdout + r.stderr); m = re.search(r"create-v4/([a-f0-9]{32})", r.stdout + r.stderr)
        if not m: raise Travado(f"avatar {n}: envio sem id (ver {lg}); não reenvio")
        idf.write_text(m.group(1))
    sh("node", HEYGEN / "heygen-estudio-baixar.mjs", "--id", idf.read_text().strip(), "--saida", mp4, "--minutos", 170, "--intervalo", 60, cwd=HEYGEN.parent, timeout=11000)


class Travado(Exception):
    """Precisa do Nei (ex.: avatar enviado sem id). Não tenta de novo sozinho."""


def dublar(e, n):
    segs = [b["dub"] for b in roteiro(e).VIDEOS[n]["blocos"] if b.get("dub")]
    if not segs: return
    d = e / f"dub-{n}"; d.mkdir(exist_ok=True); j = json.dumps([dict(text=t, start=i * 20, end=i * 20 + 15) for i, t in enumerate(segs)], ensure_ascii=False)
    if (d / f"p{len(segs)}.json").exists() and (d / "segs.json").read_text() == j: return
    for x in [*d.glob("seg_*.wav"), *d.glob("p*.json")]: x.unlink()
    (d / "segs.json").write_text(j); sh("bash", RAIZ / "motor/dublar.sh", e, d.name)


def montar(e, n):
    mp4 = e / f"{n}.mp4"; mp4.unlink(missing_ok=True)
    vaga("render", "python3", RAIZ / "motor/montar.py", e, n, saida=e / f"{n}.montar.log", timeout=10800)
    d = whisper.dur(mp4)
    if not 30 <= d <= MAX_DUR: raise RuntimeError(f"{n}: {d:.0f} s (30 a {MAX_DUR})")
    r = subprocess.run(["ffmpeg", "-i", str(mp4), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, timeout=600).stderr
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    if not -17 <= lufs <= -11: raise RuntimeError(f"{n}: volume {lufs} LUFS (esperado perto de -14)")
    q = e / "rev"; q.mkdir(exist_ok=True)
    for x in q.glob(f"{n}-*.jpg"): x.unlink()
    sh("ffmpeg", "-v", "error", "-y", "-t", 5, "-i", mp4, "-vf", "fps=1,scale=360:-2,tile=5x1", "-frames:v", 1, q / f"{n}-inicio.jpg")
    sh("ffmpeg", "-v", "error", "-y", "-i", mp4, "-vf", "fps=1/2,scale=300:-2,tile=6x3", q / f"{n}-folha%02d.jpg")


def videos(e):
    """Monta os dois, passa pelo revisor e deixa corrigir só o visual (a fala já está gravada no avatar)."""
    for n in CANAIS:
        if (e / f"{n}.ok").exists() and (e / f"{n}.mp4").exists(): continue
        for volta in range(MAX_REV + 1):
            try: montar(e, n); defeitos = revisar("revisor-video", e, f"video-{n}", VIDEO=n)
            except RuntimeError as x: defeitos = [str(x)]
            if not defeitos: (e / f"{n}.ok").write_text(f"{datetime.now():%F %H:%M}"); break
            if volta == MAX_REV: raise Descarte(f"vídeo {n} não passou: {'; '.join(defeitos)[:300]}")
            antes, guarda = digital(e), (e / "roteiro.py").read_text()
            ia("roteiro", prompt("corrige-visual", EDICAO=e, VIDEO=n, DEFEITOS="\n".join(f"- {x}" for x in defeitos)), agente=True)
            erros = validar(e)
            if erros or digital(e) != antes:
                (e / "roteiro.py").write_text(guarda); log(f"correção visual de {n} recusada: {erros or 'mexeu na fala gravada'}")


def enfileirar(vid, e, quando):
    pub = json.loads((e / "pub.json").read_text()); itens = dict(ler()[vid].get("itens", {}))
    for n in CANAIS:
        if n in itens: continue
        x = pub[n]; o = sh(X3, "enviar-arquivo", e / f"{n}.mp4", "--canal", n, "--titulo", x["titulo"], "--descricao", x["descricao"], "--tags", ",".join(x.get("tags", [])), "--origem", f"depoviral-{e.name}", "--quando", quando, "--sem-capa")
        itens[n] = int(re.search(r"item (\d+)", o).group(1)); grava(vid, itens=itens)
        log(f"x3: {n} item {itens[n]} para {quando}")


def meio_dia(casos, agora=None):
    """Próximo meio-dia ainda sem caso marcado, com pelo menos 10 min de folga."""
    agora = agora or datetime.now(); d = datetime.strptime(f"{agora:%Y-%m-%d} {HORA}", "%Y-%m-%d %H:%M")
    if agora > d - timedelta(minutes=10): d += timedelta(days=1)
    tomados = {c.get("quando") for c in casos.values() if c.get("estado") in ("agendado", "publicado")}
    while f"{d:%Y-%m-%d %H:%M}" in tomados: d += timedelta(days=1)
    return f"{d:%Y-%m-%d %H:%M}"


def produzir(vid, fila=True):
    c = ler().get(vid, {}); t = c.get("tentativas", 0) + 1
    grava(vid, estado="produzindo", tentativas=t, url=c.get("url") or f"https://www.youtube.com/watch?v={vid}", comecou=f"{datetime.now():%F %H:%M}")
    try:
        if not c.get("canal"):
            h = pagina(f"https://www.youtube.com/watch?v={vid}&hl=en"); v = json.JSONDecoder().raw_decode(h[h.index("ytInitialPlayerResponse = ") + 26:])[0]["videoDetails"]; grava(vid, canal=v["author"], titulo=v["title"])
        e = edicao(vid); log(f"{vid}: {e.name}, tentativa {t}")
        lang = preparar(vid, e); escrever(vid, e, lang)
        for n in CANAIS: avatar(e, n)
        for n in CANAIS: dublar(e, n)
        videos(e)
        if not fila: grava(vid, estado="pronto"); return "pronto"
        q = meio_dia({k: v for k, v in ler().items() if k != vid}); q = ler()[vid].get("quando") or q
        grava(vid, quando=q); enfileirar(vid, e, q); grava(vid, estado="agendado", motivo=""); return "agendado"
    except Descarte as x: grava(vid, estado="descartado", motivo=str(x)); log(f"{vid}: descartado: {x}"); return "descartado"
    except Travado as x: grava(vid, estado="travado", motivo=str(x)); log(f"{vid}: travado: {x}"); avisa(f"Falhou: depoviral {vid} — {x}"); return "travado"
    except Exception as x:
        if type(x).__name__ == "CotaEsgotada": grava(vid, estado="fila", tentativas=t - 1, motivo=str(x)); raise
        grava(vid, estado="descartado" if t >= MAX_TENT else "fila", motivo=str(x)[:400]); log(f"{vid}: erro: {x}"); return "erro"


def retoma(ate):
    """Cota acabou no meio: religa o serviço 10 min depois da volta da cota (o caso continua de onde parou)."""
    q = datetime.fromtimestamp(max(ate, datetime.now().timestamp())) + timedelta(minutes=10)
    r = subprocess.run(["systemd-run", "--user", f"--unit=depoviral-retoma-{q:%d%H%M}", f"--on-calendar={q:%Y-%m-%d %H:%M}:00", "systemctl", "--user", "start", "depoviral-diario.service"], capture_output=True, text=True)
    txt = f" · retoma sozinho às {q:%H:%M}" if r.returncode == 0 else f" · não consegui agendar a retomada: {r.stderr.strip()[:120]}"
    log(txt.strip(" ·")); return txt


def rodada(fila=True):
    casos = ler(); alvo = meio_dia({}); pl = [str(SCR / "rodada")]
    if any(c.get("quando") == alvo and c.get("estado") in ("agendado", "publicado") for c in casos.values()): log(f"já há caso para {alvo}"); return 0
    subprocess.run(pl + ["inicio", UNIDADE, alvo[:10]]); feitos = []; motivo = ""
    try:
        for _ in range(MAX_CASOS):
            casos = ler(); ordem = {"pronto": 0, "produzindo": 1, "fila": 2}
            vez = sorted((k for k, c in casos.items() if c.get("estado") in ordem and k not in feitos), key=lambda k: (ordem[casos[k]["estado"]], casos[k].get("ordem", 99), -int(casos[k].get("views") or 0)))
            if not vez: vez = [k for k in novos() if k not in feitos]
            if not vez: motivo = motivo or "a busca não trouxe depoimento real novo"; break
            feitos.append(vez[0]); r = produzir(vez[0], fila)
            if r in ("agendado", "pronto"):
                subprocess.run(pl + ["fim", UNIDADE, "ok", "--edicao", alvo[:10], "--motivo", f"{r}: {ler()[vez[0]].get('quando', '')}"]); return 0
            motivo = ler()[vez[0]].get("motivo", r)
    except Exception as x:
        motivo = f"{type(x).__name__}: {x}"; log(motivo)
        if fila and type(x).__name__ == "CotaEsgotada" and getattr(x, "ate", None): motivo += retoma(x.ate)
    subprocess.run(pl + ["fim", UNIDADE, "falhou", "--edicao", alvo[:10], "--motivo", motivo[:300]])
    avisa(f"Falhou: depoviral sem vídeo para {alvo} ({len(feitos)} caso(s) tentado(s)) — {motivo[:300]} · ver ~/projetos/arckhe-depoviral/diario/diario.log"); return 1


# ---------- depois de publicar ----------
MARCA = ("<!-- casos:inicio -->", "<!-- casos:fim -->")


def tabela(casos):
    pub = sorted((c for c in casos.values() if c.get("estado") == "publicado"), key=lambda c: c["quando"], reverse=True)[:10]
    cab = "\n| Caso do dia | Canal | Link |\n|---|---|---|\n" if pub else ""   # tabela própria: comentário HTML no meio quebra a de cima
    return cab + "\n".join(f"| {c['titulos'][n].replace('|', '/')} | {nome} ({n}) | {c['urls'][n]} |" for c in pub for n, nome in CANAIS.items() if c.get("urls", {}).get(n))


def conferir(push=True):
    mudou = []
    con = sqlite3.connect(f"file:{X3_DB}?mode=ro", uri=True, timeout=10)
    for vid, c in ler().items():
        if c.get("estado") != "agendado": continue
        urls, ruins = dict(c.get("urls", {})), []
        for n, item in c["itens"].items():
            r = con.execute("SELECT status,url,motivo FROM entregas WHERE item_id=? AND destino='youtube'", (item,)).fetchone()
            if r and r[0] == "feito" and r[1]: urls[n] = r[1]
            elif not r or r[0] not in ("aguardando", "enviando"): ruins.append(f"{n}: {r[0] + ' ' + (r[2] or '') if r else 'item sumiu do x3'}")
            elif datetime.now() > datetime.strptime(c["quando"], "%Y-%m-%d %H:%M") + timedelta(minutes=50): ruins.append(f"{n}: ainda {r[0]} no x3")
        grava(vid, urls=urls)
        if len(urls) == len(CANAIS):
            e = RAIZ / "edicoes" / c["edicao"]; pub = json.loads((e / "pub.json").read_text())
            grava(vid, estado="publicado", titulos={n: pub[n]["titulo"] for n in CANAIS}); mudou.append((vid, e)); log(f"{vid}: publicado {urls}")
        elif ruins and not c.get("avisado"): grava(vid, avisado=True); avisa(f"Falhou: depoviral {c['edicao']} não saiu inteiro ao meio-dia — {'; '.join(ruins)[:300]}")
    con.close()
    if not mudou: return 0
    for f in ("README.md", "README.en.md", "README.es.md"):
        t = (RAIZ / f).read_text(); a, resto = t.split(MARCA[0]); b = resto.split(MARCA[1])[1]
        (RAIZ / f).write_text(f"{a}{MARCA[0]}\n{tabela(ler())}\n{MARCA[1]}{b}")
    if not push: return 0
    git = lambda *a: sh("git", "-C", RAIZ, *a)
    for vid, e in mudou:
        for u in ler()[vid]["urls"].values():
            subprocess.run(["python3", str(P / "guia-videos/guia_videos.py"), "vincular", u, "depoviral", "--tipo", "exemplo"], capture_output=True, timeout=900)
    arqs = ["README.md", "README.en.md", "README.es.md", "diario/casos.json"] + [f"edicoes/{e.name}" for _, e in mudou]
    git("add", "--", *arqs); git("commit", "-m", f"casos publicados: {', '.join(e.name for _, e in mudou)}", "--", *arqs)
    git("pull", "--rebase", "--autostash"); git("push"); return 0


def main():
    a = sys.argv[1:]
    if "--status" in a:
        for k, c in ler().items(): print(k, c.get("estado"), c.get("quando", ""), c.get("canal", ""), "·", c.get("motivo") or c.get("nota", "")[:90])
        return 0
    if "--buscar" in a:
        for v in candidatos(buscar(), ler()): print(v["id"], v["views"], v["canal"], "·", v["titulo"][:90])
        return 0
    nome = ".lock-conferir" if "--conferir" in a else ".lock"; trava = open(AQUI / nome, "w")
    try: fcntl.flock(trava, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError: log("outra rodada em andamento; saio"); return 0
    if "--conferir" in a: return conferir("--sem-push" not in a)
    if "--caso" in a: r = produzir(a[a.index("--caso") + 1], "--sem-fila" not in a); print(r); return 0 if r in ("agendado", "pronto") else 1
    return rodada("--sem-fila" not in a)


if __name__ == "__main__": sys.exit(main())
