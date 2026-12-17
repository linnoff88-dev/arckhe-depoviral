import json, sys, tempfile, unittest
from datetime import datetime
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import depoviral as d

PW = [dict(word=w, start=10 + i * .4, end=10.3 + i * .4) for i, w in enumerate("basicamente eu fui demitido pela inteligência artificial".split())]
URL = "https://www.youtube.com/watch?v=x"
ROT = '''
PESSOA = dict(nome="Ana", data="01/12/2026")
F = "<div>arckhe</div>"
C = dict(tipo="clip", ini=10, fim=14, foco=.5, leg=[(10, "eu fui demitida")])
def N(t): return dict(tipo="nei", fala=t, op=None, vis=[dict(de="", img="card", txt=["A"]), dict(de="depois disso", img="@20,23,.5", txt=[])])
VIDEOS = {n: dict(fim=F, manchete=["A", "B"], faixas=[], blocos=[C, N(n + " ela conta a história dela e depois disso " + "segue a vida com calma " * 45)]) for n in ("lives1", "lives3")}
'''


class T(unittest.TestCase):
    def setUp(self):
        self.e = Path(tempfile.mkdtemp()); (self.e / "ref").mkdir()
        (self.e / "ref/info.json").write_text(json.dumps(dict(url=URL, canal="Canal da Ana"))); (self.e / "ref/palavras.json").write_text(json.dumps(PW))
        (self.e / "BRIEF.md").write_text("x"); (self.e / "roteiro.py").write_text(ROT)
        self.fatos([dict(seg=10, literal="fui demitido pela inteligência artificial", uso="manchete")])
        self.pub = {n: dict(titulo=f"Um título bem claro {n}", descricao=f"{URL} https://arckhe Canal da Ana") for n in d.CANAIS}; self.grava_pub()
        p = mock.patch.object(d.whisper, "dur", return_value=300.0); p.start(); self.addCleanup(p.stop)
    def fatos(self, f): (self.e / "fatos.json").write_text(json.dumps(f))
    def grava_pub(self): (self.e / "pub.json").write_text(json.dumps(self.pub))

    def test_edicao_boa_passa(self): self.assertEqual(d.validar(self.e), [])
    def test_frase_inventada_reprova(self):
        self.fatos([dict(seg=10, literal="perdi a casa e a família inteira", uso="manchete")]); self.assertIn("não está na transcrição", " ".join(d.validar(self.e)))
    def test_frase_em_outro_segundo_reprova(self):
        self.fatos([dict(seg=200, literal="fui demitido pela inteligência artificial", uso="manchete")]); self.assertIn("não está na transcrição", " ".join(d.validar(self.e)))
    def test_descricao_sem_credito_reprova(self):
        self.pub["lives1"]["descricao"] = "https://arckhe"; self.grava_pub(); self.assertIn("link do vídeo original", " ".join(d.validar(self.e)))
    def test_mesmo_titulo_reprova(self):
        self.pub["lives1"]["titulo"] = self.pub["lives3"]["titulo"]; self.grava_pub(); self.assertIn("mesmo título", " ".join(d.validar(self.e)))
    def test_visual_fora_da_fala_reprova(self):
        (self.e / "roteiro.py").write_text(ROT.replace('de="depois disso"', 'de="nunca falado"')); self.assertIn("não está na fala", " ".join(d.validar(self.e)))
    def test_mudar_a_fala_muda_a_digital(self):
        a = d.digital(self.e); (self.e / "roteiro.py").write_text(ROT.replace("ela conta", "ela diz")); self.assertNotEqual(a, d.digital(self.e))

    def test_meio_dia(self):
        self.assertEqual(d.meio_dia({}, datetime(2026, 12, 17, 1, 0)), "2026-12-17 12:00")
        self.assertEqual(d.meio_dia({}, datetime(2026, 12, 17, 11, 55)), "2026-12-18 12:00")
        self.assertEqual(d.meio_dia({"a": dict(estado="agendado", quando="2026-12-17 12:00")}, datetime(2026, 12, 17, 1, 0)), "2026-12-18 12:00")
    def test_busca_vazia_e_falha(self):
        with mock.patch.object(d, "pagina", side_effect=OSError("rede")), mock.patch.object(d, "log"), self.assertRaises(RuntimeError): d.buscar()
    def test_candidatos_filtram(self):
        b = dict(dur=600, views=50000, publicado="2mo ago"); A = {i: dict(b, id=i, titulo=t, canal=c, **k) for i, t, c, k in (("1", "AI took my job", "novo", {}), ("2", "AI took my job", "Emily Hong", {}), ("3", "Jobs and AI", "grande", {}), ("5", "visto", "z", {}))}
        A["4"] = dict(b, id="4", titulo="my job", canal="curto", dur=40)
        self.assertEqual([v["id"] for v in d.candidatos(A, {"5": {}, "e": dict(canal="Emily Hong")})], ["1", "3"])
    def test_avatar_enviado_sem_id_nao_reenvia(self):
        (self.e / "avatar").mkdir(); (self.e / "avatar/lives3.envio.log").write_text("caiu")
        with mock.patch.object(d.subprocess, "run") as r, self.assertRaises(d.Travado): d.avatar(self.e, "lives3")
        r.assert_not_called()


if __name__ == "__main__": unittest.main()
