# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""Blu-ray de teste -> MKV: tempos, faixas, capitulos, conferencia. Precisa do FFmpeg (5 ou mais novo)."""
import gzip
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import EternalRemux_bd as bd
import EternalRemux_core as core
from tests import disco as D

AMOSTRAS = Path(__file__).resolve().parent / "amostras"


def sondar(arquivo):
    return json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-show_chapters",
                                      "-of", "json", str(arquivo)], stdout=subprocess.PIPE, check=True).stdout)


@unittest.skipUnless(D.tem_ffmpeg(), "precisa do FFmpeg")
class TestRemux(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="eternalremux_teste_"))
        cls.raiz = D.disco_padrao(cls.tmp / "Disco de Teste")
        cls.f = core.achar_ferramentas()
        cls.disco = bd.abrir(cls.raiz)
        cls.msgs = []

    @classmethod
    def tearDownClass(cls):
        cls.disco.fechar()
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def gerar(self, origem, op=None, pasta="saida"):
        op = op or core.Opcoes()
        res = core.executar(self.disco, [origem], self.tmp / pasta, op, self.f, self.msgs.append)
        plano, final, ok, conf, erro = res[0]
        self.assertEqual(erro, "", erro)
        self.assertTrue(ok, "\n".join(self.msgs[-12:]))
        if op.conferir:
            self.assertTrue(conf and all(c[1] for c in conf))
        return plano, final

    def test_assistir_tudo_emenda_sem_continuidade(self):
        """00001 (relógio 600 s) + 00002 (relógio 1000 s): o 2o clipe entra aos 6 s, como no player."""
        pl = self.disco.playlist("00000")
        plano, final = self.gerar(pl)
        self.assertEqual(final.name, "Disco de Teste - 00000.mkv")
        s = sondar(final)
        self.assertEqual([(x["codec_name"], x.get("tags", {}).get("language"), x["disposition"]["default"])
                          for x in s["streams"]], [("h264", None if "language" not in s["streams"][0].get("tags", {})
                                                    else s["streams"][0]["tags"]["language"], 1),
                                                   ("pcm_s24le", "por", 1), ("ac3", "eng", 0)])
        self.assertEqual(s["streams"][1]["tags"].get("title"), "LPCM 2.0 24 bits")
        caps = [float(c["start_time"]) for c in s["chapters"]]
        desloc = plano.capitulos_us[1] / 1e6 - 3.0            # o AC-3 comeca 5,3 ms antes do video no disco
        self.assertAlmostEqual(desloc, 0.005333, places=5)
        for obtido, esperado in zip(caps, [0.0, 3.0 + desloc, 6.0 + desloc]):
            self.assertAlmostEqual(obtido, esperado, delta=0.0011)
        self.assertAlmostEqual(float(s["format"]["duration"]), 11.0 + desloc, delta=0.05)
        # sincronia: quadro branco e bipe juntos (o MKV guarda tempos em ms)
        fl = D.flashes(final)
        bi = D.bipes(final, 0)
        esperado = [desloc + k for k in range(6)] + [6.0 + desloc + k for k in range(5)]
        self.assertEqual(len(fl), 11, fl)
        self.assertEqual(len(bi), 11, bi)
        for a, b, e in zip(fl, bi, esperado):
            self.assertAlmostEqual(a, e, delta=0.0011)
            self.assertAlmostEqual(b, e, delta=0.0011)
        # AC-3: o 1o pacote do 2o clipe fica no horario do disco (5,3 ms antes do video dele). O ultimo quadro de
        # AC-3 do 1o clipe passa um pouco do fim dele: nada e cortado (fica por cima, como no disco).
        pk = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:1", "-show_entries",
                                        "packet=pts_time", "-of", "json", str(final)], stdout=subprocess.PIPE,
                                       check=True).stdout)["packets"]
        tempos = sorted(float(x["pts_time"]) for x in pk)
        depois = [x for x in tempos if x >= 6.0 - 0.0006]
        self.assertAlmostEqual(depois[0], 6.0, delta=0.0011)
        self.assertEqual(len(tempos), 188 + 157)                # nenhum quadro de AC-3 perdido (6 s + 5 s)

    def test_lista_do_concat(self):
        pl = self.disco.playlist("00000")
        plano = core.planejar(self.disco, pl, self.tmp / "x", None, core.Opcoes(), self.f)
        lista = core.escrever_concat(plano, self.tmp / "lista.ffconcat").read_text("utf-8")
        self.assertIn("duration 6.000000", lista)              # o 2o clipe comeca exatamente 6 s depois
        self.assertEqual(lista.count("file '"), 2)
        self.assertFalse(plano.por_id)

    def test_trecho_de_clipe(self):
        """00004: do 2,0 s ao 6,5 s do clipe 00003 (LPCM 16 bits 5.1)."""
        plano, final = self.gerar(self.disco.playlist("00004"))
        self.assertIsNone(plano.itens[0].inpoint_us)                 # sem busca por tempo no .m2ts:
        self.assertTrue(plano.itens[0].caminho.startswith("subfile,"))  # le a partir do byte do quadro-chave
        self.assertIsNotNone(plano.itens[0].outpoint_us)
        s = sondar(final)
        self.assertEqual([x["codec_name"] for x in s["streams"]], ["h264", "pcm_s16le"])
        self.assertEqual(s["streams"][1]["channels"], 6)
        self.assertEqual(s["streams"][1]["tags"]["language"], "jpn")
        self.assertAlmostEqual(float(s["format"]["duration"]), 4.5, delta=0.15)
        self.assertEqual(len(s["chapters"]), 2)
        # o video comeca no quadro-chave do ponto IN (602 s, um quadro branco), junto com o bipe; o audio que
        # o disco tem logo antes do IN tambem vem (nada e cortado no meio)
        fl, bi = D.flashes(final), D.bipes(final, 0)
        self.assertEqual(len(fl), 5)
        desloc = plano.capitulos_us[1] / 1e6 - 2.0
        for a, b, k in zip(fl, bi, range(5)):
            self.assertAlmostEqual(a, desloc + k, delta=0.0011)
            self.assertAlmostEqual(b, desloc + k, delta=0.0011)
        pk = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                                        "packet=flags", "-read_intervals", "%+#1", "-of", "json", str(final)],
                                       stdout=subprocess.PIPE, check=True).stdout)["packets"]
        self.assertIn("K", pk[0]["flags"])                     # o 1o pacote de video e o quadro-chave

    def test_flac(self):
        plano, final = self.gerar(self.disco.playlist("00004"), core.Opcoes(lpcm="flac"), "flac")
        s = sondar(final)
        self.assertEqual(s["streams"][1]["codec_name"], "flac")
        self.assertEqual(s["streams"][1]["channels"], 6)

    def test_angulo_2(self):
        plano, final = self.gerar(self.disco.playlist("00008"), core.Opcoes(angulo=2), "angulo")
        self.assertEqual([it.clipe for it in plano.itens], ["00010"])

    def test_um_clipe_inteiro(self):
        plano, final = self.gerar("00009", pasta="clipe")
        self.assertEqual(final.name, "Disco de Teste - clipe 00009.mkv")
        s = sondar(final)
        self.assertEqual([x["codec_name"] for x in s["streams"]], ["h264", "pcm_s16le"])
        self.assertAlmostEqual(float(s["format"]["duration"]), 4.0, delta=0.05)
        self.assertEqual(s["chapters"], [])

    def test_sem_nucleo_e_sem_conferir(self):
        plano, final = self.gerar(self.disco.playlist("00001"), core.Opcoes(conferir=False), "rapido")
        self.assertTrue(final.is_file())

    def test_conferencia_pega_diferenca(self):
        """A conferencia tem que reclamar se o MKV nao for o da playlist."""
        p1 = core.planejar(self.disco, self.disco.playlist("00001"), self.tmp / "dif", None, core.Opcoes(), self.f)
        p2 = core.planejar(self.disco, self.disco.playlist("00002"), self.tmp / "dif", None, core.Opcoes(), self.f)
        parcial, problemas, _ = core.remuxar(p2, self.f)
        conf = core.conferir(p1, parcial, self.f)
        self.assertFalse(all(c[1] for c in conf))
        self.assertFalse(conf[0][1])                            # o video e outro

    def test_nome_de_arquivo(self):
        self.assertEqual(core.nome_de_arquivo('Pink Floyd: "Live"/1972?. '), "Pink Floyd Live 1972")
        self.assertEqual(core.nome_de_arquivo(""), "Blu-ray")


@unittest.skipUnless(D.tem_ffmpeg(), "precisa do FFmpeg")
class TestOutrosDiscos(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="eternalremux_teste_"))
        self.f = core.achar_ferramentas()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_faixas_em_outra_ordem_no_segundo_clipe(self):
        r = D.preparar_pastas(self.tmp / "ordem")
        st = r / "BDMV" / "STREAM"
        au = ("lpcm24", "ac3")
        D.gerar_clipe(st / "00001.m2ts", 1, duracao=3, inicio=600.0, audio=au)
        D.gerar_clipe(st / "00002.m2ts", 2, duracao=3, inicio=800.0, audio=au, ordem=[0, 2, 1])
        fx = D.faixas_stn(au, ["por", "eng"])
        D.salvar_mpls(r, "00000", D.mpls([{"clipe": "00001", "entrada": D.T(600), "saida": D.T(603), "faixas": fx},
                                          {"clipe": "00002", "entrada": D.T(800), "saida": D.T(803), "faixas": fx}]))
        d = bd.abrir(r)
        res = core.executar(d, d.playlists, self.tmp / "saida", core.Opcoes(), self.f, lambda t: None)
        plano, final, ok, conf, erro = res[0]
        self.assertTrue(ok, erro)
        self.assertTrue(plano.por_id)
        s = sondar(final)
        self.assertEqual([x["codec_name"] for x in s["streams"]], ["h264", "pcm_s24le", "ac3"])
        self.assertEqual(len(D.bipes(final, 0)), 6)
        self.assertAlmostEqual(D.bipes(final, 0)[3], D.flashes(final)[3], delta=0.0011)

    def test_iso_lida_direto(self):
        iso = self.tmp / "mini.iso"
        with gzip.open(AMOSTRAS / "mini.iso.gz", "rb") as f, open(iso, "wb") as g:
            shutil.copyfileobj(f, g)
        d = bd.abrir(iso)
        try:
            res = core.executar(d, d.playlists, self.tmp / "saida", core.Opcoes(), self.f, lambda t: None)
        finally:
            d.fechar()
        plano, final, ok, conf, erro = res[0]
        self.assertTrue(ok, erro)
        s = sondar(final)
        self.assertEqual([x["codec_name"] for x in s["streams"]], ["h264", "pcm_s24le", "ac3", "hdmv_pgs_subtitle"])
        self.assertEqual([x.get("tags", {}).get("language") for x in s["streams"][1:]], ["por", "eng", "por"])
        self.assertEqual(len(s["chapters"]), 2)
        self.assertEqual(s["format"]["tags"].get("ETERNALREMUX_ORIGEM"), "00000.mpls")


class TestStreamhash(unittest.TestCase):
    """1.1.3: o resultado do `streamhash` nos dois formatos do FFmpeg (ate o 9.0.x e o da versao em desenvolvimento)."""

    H = ["8ac9a3f31f7c8a3ed58b5b5a3610247b", "0123456789abcdef0123456789abcdef"]

    def test_formato_antigo(self):
        texto = "0,v,MD5=8ac9a3f31f7c8a3ed58b5b5a3610247b\n1,a,MD5=0123456789ABCDEF0123456789ABCDEF\n"
        self.assertEqual(core.ler_streamhash(texto), self.H)

    def test_formato_novo(self):
        texto = ("#format: stream checksums\n#version: 2\n#hash: MD5\n#software: Lavf63.20.101\n"
                 "#tb 0: 1/90000\n#media_type 0: video\n#codec_id 0: rawvideo\n#tb 1: 1/48000\n"
                 "#media_type 1: audio\n#codec_id 1: pcm_s32le\n#stream#, size, hash\n"
                 "0,  248832000, 8ac9a3f31f7c8a3ed58b5b5a3610247b\n1,     768000, 0123456789abcdef0123456789abcdef\n")
        self.assertEqual(core.ler_streamhash(texto), self.H)

    def test_nada_lido_nao_e_diferente(self):
        self.assertEqual(core.ler_streamhash(""), [])
        self.assertIn("não deu para conferir", core._sem_md5(None, None))
        self.assertIn("do MKV", core._sem_md5("8ac9a3f31f7c8a3ed58b5b5a3610247b", None))

    @unittest.skipUnless(D.tem_ffmpeg(), "precisa do FFmpeg")
    def test_com_o_ffmpeg_deste_computador(self):
        """O MD5 lido do FFmpeg instalado (qualquer formato) e o do md5 de tudo, calculado aqui mesmo."""
        import hashlib
        antes = sorted(Path(tempfile.gettempdir()).glob("eternalremux_hash_*.txt"))
        tmp = Path(tempfile.mkdtemp(prefix="eternalremux_t_md5_"))
        try:
            wav = tmp / "s.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=d=0.2:sample_rate=48000",
                            "-c:a", "pcm_s16le", str(wav)], check=True, stdin=subprocess.DEVNULL)
            f = core.achar_ferramentas()
            h = core._hashes(["-i", str(wav)], ["0:0"], ["pcm_s32le"], f, [], 200000, None, None, 0.0, 1.0)
            pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-map", "0:0", "-c:a", "pcm_s32le",
                                  "-f", "s32le", "-"], stdout=subprocess.PIPE, check=True,
                                 stdin=subprocess.DEVNULL).stdout
            self.assertEqual(h, [hashlib.md5(pcm).hexdigest()])
            self.assertEqual(sorted(Path(tempfile.gettempdir()).glob("eternalremux_hash_*.txt")), antes)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
