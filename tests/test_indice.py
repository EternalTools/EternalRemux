# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""
1.1.2: o clipe e lido uma vez so (indice dos pacotes) em vez de buscar cada marca de capitulo; o FFmpeg parado e
interrompido; a barra de progresso anda em todas as etapas.
"""
import gzip
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

import EternalRemux_bd as bd
import EternalRemux_core as core
import EternalRemux_udf as udf
from tests import disco as D


class TestRodar(unittest.TestCase):
    """O vigia do _rodar: nada de esperar para sempre por um programa parado."""

    def test_programa_mudo_e_parado(self):
        t0 = time.monotonic()
        with self.assertRaises(RuntimeError) as e:
            core._rodar([sys.executable, "-c", "import time; time.sleep(30)"], silencio_max=1)
        self.assertLess(time.monotonic() - t0, 10)
        self.assertIn("sem avançar", str(e.exception))

    def test_progresso_parado_e_parado(self):
        # escreve o progresso sem parar, mas o horario nao anda (como o FFmpeg 7+ quando trava lendo o disco)
        script = "import sys, time\nfor _ in range(300):\n    print('out_time_us=5000', flush=True)\n" \
                 "    time.sleep(0.05)\n"
        t0 = time.monotonic()
        with self.assertRaises(RuntimeError):
            core._rodar([sys.executable, "-c", script], silencio_max=1)
        self.assertLess(time.monotonic() - t0, 10)

    def test_progresso_andando_nao_e_parado(self):
        script = "import time\nfor i in range(30):\n    print('out_time_us=%d' % (i * 1000), flush=True)\n" \
                 "    time.sleep(0.05)\n"
        linhas = []
        core._rodar([sys.executable, "-c", script], linhas.append, silencio_max=1)
        self.assertEqual(len(linhas), 30)

    def test_cancelar(self):
        ev = threading.Event()
        threading.Timer(0.5, ev.set).start()
        with self.assertRaises(core.Cancelado):
            core._rodar([sys.executable, "-c", "import time; time.sleep(30)"], cancelar=ev)

    def test_erros_a_parte_nao_misturam_com_os_dados(self):
        script = ("import sys\nfor i in range(2000):\n    sys.stdout.write('%d,1.0,1.0,%d,K_\\n' % (i, i * 192))\n"
                  "    if i % 100 == 0:\n        sys.stderr.write('aviso no meio, K\\n')\n"
                  "sys.stderr.write('ultimo erro\\n'); sys.exit(3)\n")
        linhas = []
        with self.assertRaises(RuntimeError) as e:
            core._rodar([sys.executable, "-c", script], linhas.append, erros_a_parte=True)
        self.assertEqual(len(linhas), 2000)
        self.assertTrue(all(l.count(",") == 4 for l in linhas))
        self.assertIn("ultimo erro", str(e.exception))


class TestIndiceSemArquivo(unittest.TestCase):
    def test_quebra_de_relogio(self):
        ind = core.Indice()
        for i, t in enumerate([600.0, 600.04, 600.08, 0.5, 0.54]):
            ind.adicionar(0, t, t, i * 1000, i == 0)
        self.assertEqual(len(ind.quebras), 1)
        with self.assertRaises(RuntimeError) as e:
            core._sem_quebras(ind, "00001.m2ts")
        self.assertIn("recomeça", str(e.exception))

    def test_sem_horario_usa_o_anterior(self):
        ind = core.Indice()
        ind.adicionar(1, 10.0, 10.0, 0, False)
        ind.adicionar(1, float("nan"), float("nan"), 192, False)
        self.assertEqual(list(ind.fluxos[1]["pts"]), [10.0, 10.0])
        self.assertEqual(ind.primeiro_depois(1, 9.0), 0)
        self.assertIsNone(ind.primeiro_depois(1, 11.0))

    def test_progresso_com_horarios_do_disco(self):
        visto = []
        ler = core._progresso(10_000_000, lambda x: visto.append(round(x, 3)), 0.5, 0.5, base_us=600_000_000)
        for us in (600_000_000, 605_000_000, 610_000_000, 700_000_000):
            ler("out_time_us=%d" % us)
        self.assertEqual(visto, [0.5, 0.75, 1.0, 1.0])


@unittest.skipUnless(D.tem_ffmpeg(), "precisa do FFmpeg")
class TestIndiceDoClipe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="eternalremux_ind_"))
        cls.raiz = D.preparar_pastas(cls.tmp / "Disco Indice")
        st = cls.raiz / "BDMV" / "STREAM"
        D.gerar_clipe(st / "00001.m2ts", 1, duracao=10, fps=25, inicio=600.0, audio=("lpcm24", "ac3"), video="mpeg2")
        fx = D.faixas_stn(("lpcm24", "ac3"))
        fx[0]["cod"] = D.MPEG2
        a = {"clipe": "00001", "entrada": D.T(600), "saida": D.T(610), "faixas": fx}
        D.salvar_mpls(cls.raiz, "00000", D.mpls([a], [(1, 0, D.T(600)), (1, 0, D.T(603.84)), (1, 0, D.T(607))]))
        cls.disco = bd.abrir(cls.raiz)
        cls.f = core.achar_ferramentas()
        cls.clipe = cls.disco.caminho_clipe("00001")

    @classmethod
    def tearDownClass(cls):
        cls.disco.fechar()
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def setUp(self):
        core._INDICES.clear()

    def test_quadros_chave_iguais_aos_do_ffprobe(self):
        progresso = []
        ind = core.indice_do_clipe(self.clipe, self.f, None, progresso.append, None,
                                   self.disco.tamanho_clipe("00001"), "00001.m2ts")
        p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "packet=pts_time,flags", "-of", "json", self.clipe], stdout=subprocess.PIPE, check=True)
        esperado = sorted(float(x["pts_time"]) for x in json.loads(p.stdout)["packets"] if "K" in x["flags"])
        pts, _lista = ind.chaves(0)
        self.assertEqual([round(x, 6) for x in pts], [round(x, 6) for x in esperado])
        self.assertGreater(len(pts), 15)                         # GOP de 12 quadros em 10 s
        self.assertEqual(progresso[-1], 1.0)
        self.assertTrue(all(b >= a for a, b in zip(progresso, progresso[1:])))
        self.assertFalse(ind.quebras)
        # a segunda vez vem da memoria (nao le o arquivo de novo)
        self.assertIs(core.indice_do_clipe(self.clipe, self.f), ind)

    def test_executar_mostra_progresso_e_le_o_clipe_uma_vez(self):
        lidos, pares = [], []
        original = core.indice_do_clipe

        def contar(url, *a, **k):
            if url not in core._INDICES:
                lidos.append(url)
            return original(url, *a, **k)
        core.indice_do_clipe = contar
        try:
            def prog(x, t=""):
                pares.append((x, t))
            res = core.executar(self.disco, [self.disco.playlist("00000")], self.tmp / "saida",
                                core.Opcoes(por_capitulo=True), self.f, lambda t: None, prog)
        finally:
            core.indice_do_clipe = original
        self.assertEqual([r[2] for r in res], [True, True, True])
        self.assertEqual(lidos, [self.clipe])                    # 3 capitulos, o clipe lido uma vez so
        barra = [x for x, _t in pares]
        self.assertTrue(all(b >= a - 1e-9 for a, b in zip(barra, barra[1:])))   # a barra nunca volta
        self.assertAlmostEqual(barra[-1], 1.0)
        etapas = [t for i, (_x, t) in enumerate(pares) if t and (i == 0 or pares[i - 1][1] != t)]
        self.assertEqual(etapas[0], "lendo 00001.m2ts")
        self.assertEqual(etapas[1:], ["montando", "conferindo", "pronto"])
        # a leitura do clipe fica no comeco da barra; montar e conferir, no resto
        self.assertLessEqual(max(x for x, t in pares if t.startswith("lendo")), 0.15 + 1e-9)


@unittest.skipUnless(D.tem_ffmpeg(), "precisa do FFmpeg")
class TestLeituraEmPedacos(unittest.TestCase):
    """
    O clipe lido da ISO em pedacos (concat de subfile, como os de 1 GiB nos discos grandes) da exatamente o mesmo
    resultado que lido num trecho so. As ISOs dos testes sao pequenas, entao aqui os pedacos sao de 64 KB.
    """

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="eternalremux_pedacos_"))
        cls.iso = cls.tmp / "MPEG2 TESTE.iso"
        with gzip.open(Path(__file__).resolve().parent / "amostras" / "mpeg2_480i_capitulos.iso.gz") as f, \
                open(cls.iso, "wb") as g:
            shutil.copyfileobj(f, g)
        cls.f = core.achar_ferramentas()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def _gerar(self, pasta, pedaco):
        original = udf.PEDACO_MAX
        udf.PEDACO_MAX = pedaco
        core._INDICES.clear()
        core._LEITURA_OK.clear()
        d = bd.abrir(self.iso)
        try:
            url = d.caminho_clipe("00000")
            self.assertEqual(url.startswith("concat:"), pedaco < d.tamanho_clipe("00000"))
            res = []
            for cap in (True, False):                     # um MKV por capitulo, e a playlist inteira
                res += core.executar(d, d.playlists, self.tmp / pasta / str(cap), core.Opcoes(por_capitulo=cap),
                                     self.f, lambda t: None)
            return res
        finally:
            d.fechar()
            udf.PEDACO_MAX = original

    def _hash(self, arquivo):
        p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arquivo), "-map", "0", "-c", "copy", "-f",
                            "streamhash", "-"], stdout=subprocess.PIPE, check=True)
        return p.stdout

    def test_mesmo_resultado(self):
        inteiro = self._gerar("inteiro", 1 << 30)
        pedacos = self._gerar("pedacos", 64 * 1024)
        self.assertEqual(len(inteiro), 4)                  # 3 capitulos + a playlist
        self.assertTrue(all(r[2] for r in inteiro + pedacos))
        for a, b in zip(inteiro, pedacos):
            self.assertEqual(self._hash(a[1]), self._hash(b[1]), b[1].name)


@unittest.skipUnless(D.tem_ffmpeg(), "precisa do FFmpeg")
class TestConferirLeitura(unittest.TestCase):
    """Se o FFmpeg nao le o clipe desde o 1o byte (como o subfile do FFmpeg 8/9 acima de 2 GiB), para tudo."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="eternalremux_leitura_"))
        cls.clipe = cls.tmp / "00001.m2ts"
        D.gerar_clipe(cls.clipe, 1, duracao=4, fps=25, inicio=600.0, audio=("lpcm24",))
        cls.f = core.achar_ferramentas()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def setUp(self):
        core._LEITURA_OK.clear()

    def test_leitura_certa(self):
        core._sondar_clipe(str(self.clipe), self.f)
        self.assertIn(str(self.clipe), core._LEITURA_OK)
        pts, pos = core._primeiro_pes(self.clipe.read_bytes()[:1 << 20], 0x1011)
        self.assertEqual(pts, 600 * 90000)

    def test_ffmpeg_pulando_o_comeco(self):
        # o FFmpeg le a partir de ~1/3 do arquivo, mas os bytes "de verdade" sao os do comeco
        tam = self.clipe.stat().st_size
        url = udf.url_trecho(self.clipe, (tam // 3) // 192 * 192, tam)
        original = core._ler_comeco
        core._ler_comeco = lambda u, n: original(str(self.clipe), n)
        try:
            with self.assertRaises(RuntimeError) as e:
                core.conferir_leitura(url, self.f, 0x1011)
        finally:
            core._ler_comeco = original
        self.assertIn("não está lendo o clipe desde o começo", str(e.exception))


@unittest.skipUnless(D.tem_ffmpeg(), "precisa do FFmpeg")
class TestBaseDeTempo(unittest.TestCase):
    def test_opcao_que_o_ffmpeg_aceita(self):
        # o FFmpeg 9 nao aceita mais "-enc_time_base -1"; a conferencia tem que usar o que esta versao aceita
        f = core.achar_ferramentas()
        p = subprocess.run([f.ffmpeg, "-hide_banner", "-v", "error", "-f", "lavfi", "-i", "testsrc2=d=0.2",
                            "-c:v", "rawvideo", "-enc_time_base:0", core._base_do_arquivo(f), "-f", "framemd5",
                            "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 0, p.stderr.decode("utf-8", "replace"))


if __name__ == "__main__":
    unittest.main()
