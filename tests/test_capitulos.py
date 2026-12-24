# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""Um MKV por capitulo: cortes no quadro-chave, nenhum quadro nem amostra perdidos, GOP aberto e fechado."""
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


def quadros(arquivo):
    """[(horario, tipo)] de cada quadro decodificado."""
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_frames", "-show_entries",
                        "frame=pts_time,pict_type", "-of", "json", str(arquivo)], stdout=subprocess.PIPE, check=True)
    return [(float(f["pts_time"]), f.get("pict_type")) for f in json.loads(p.stdout)["frames"]]


def amostras(arquivo, faixa=0):
    """Quantas amostras (por canal) a faixa de audio tem, decodificando."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arquivo), "-map", "0:a:%d" % faixa, "-ac", "1", "-f",
                        "s32le", "-c:a", "pcm_s32le", "-"], stdout=subprocess.PIPE, check=True)
    return len(p.stdout) // 4


class TestSegmentos(unittest.TestCase):
    def test_pedacos(self):
        fx = D.faixas_stn(("lpcm24",))
        pl = bd.ler_mpls(D.mpls([{"clipe": "00001", "entrada": D.T(600), "saida": D.T(620), "faixas": fx},
                                 {"clipe": "00002", "entrada": D.T(900), "saida": D.T(910), "faixas": fx}],
                                [(1, 0, D.T(600)), (1, 0, D.T(605)), (1, 0, D.T(615)), (1, 1, D.T(905))]))
        segs = core.segmentos_por_capitulo(pl)
        self.assertEqual([(k, a / 45000, b / 45000) for k, a, b, _ in segs],
                         [(0, 0.0, 5.0), (1, 5.0, 15.0), (2, 15.0, 25.0), (3, 25.0, 30.0)])
        self.assertEqual([(i, e / 45000, s / 45000) for i, e, s in segs[2][3]], [(0, 615.0, 620.0), (1, 900.0, 905.0)])
        sem = bd.ler_mpls(D.mpls([{"clipe": "00001", "entrada": D.T(600), "saida": D.T(620), "faixas": fx}]))
        self.assertEqual(len(core.segmentos_por_capitulo(sem)), 1)


@unittest.skipUnless(D.tem_ffmpeg(), "precisa do FFmpeg")
class TestCapitulos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="eternalremux_cap_"))
        r = D.preparar_pastas(cls.tmp / "Disco Capitulos")
        st = r / "BDMV" / "STREAM"
        # 00001: MPEG-2 com GOP aberto de 0,48 s (12 quadros a 25 q/s); 00002: H.264 com GOP fechado de 1 s
        D.gerar_clipe(st / "00001.m2ts", 1, duracao=12, fps=25, inicio=600.0, audio=("lpcm24", "ac3"), video="mpeg2")
        D.gerar_clipe(st / "00002.m2ts", 2, duracao=8, fps=25, inicio=900.0, audio=("lpcm24", "ac3"))
        fx = D.faixas_stn(("lpcm24", "ac3"), ["eng", "por"])
        fx[0]["cod"] = D.MPEG2
        a = {"clipe": "00001", "entrada": D.T(600), "saida": D.T(612), "faixas": fx}
        b = {"clipe": "00002", "entrada": D.T(900), "saida": D.T(908), "faixas": D.faixas_stn(("lpcm24", "ac3"))}
        # marcas: 3,84 s (= quadro-chave), 7,0 s (entre quadros-chave: o anterior e 6,72 s)
        D.salvar_mpls(r, "00000", D.mpls([a], [(1, 0, D.T(600)), (1, 0, D.T(603.84)), (1, 0, D.T(607.0))]))
        D.salvar_mpls(r, "00001", D.mpls([b], [(1, 0, D.T(900)), (1, 0, D.T(903)), (1, 0, D.T(906))]))
        # capitulo que atravessa os dois clipes (do 9 s do 1o ao 2 s do 2o)
        D.salvar_mpls(r, "00002", D.mpls([a, b], [(1, 0, D.T(600)), (1, 0, D.T(608.64)), (1, 1, D.T(902))]))
        cls.disco = bd.abrir(r)
        cls.f = core.achar_ferramentas()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def gerar(self, nome, pasta, **op):
        res = core.executar(self.disco, [self.disco.playlist(nome)], self.tmp / pasta,
                            core.Opcoes(por_capitulo=True, **op), self.f, lambda t: None)
        for t, final, ok, conf, erro in res:
            self.assertEqual(erro, "")
            self.assertTrue(ok, "%s: %s" % (final, conf))
        return res

    def test_gop_aberto(self):
        res = self.gerar("00000", "aberto")
        self.assertEqual([r[1].name for r in res], ["Disco Capitulos - 00000 - %02d.mkv" % k for k in (1, 2, 3)])
        cortes = [r[0] for r in res]
        self.assertEqual([round(c.ini.t, 3) if c.ini else None for c in cortes], [None, 603.84, 606.72])
        total = 12 * 25
        soma, copias = 0, 0
        for c, final in ((r[0], r[1]) for r in res):
            q = quadros(final)
            self.assertEqual(q[0][1], "I")                      # todo capitulo comeca num quadro inteiro
            if c.ini is not None:
                self.assertAlmostEqual(q[0][0], 0.0, delta=0.0011)
            fim = (c.fim.t - c.origem_s) if c.fim else None
            if fim is not None and c.fim.fim_lideres is not None:
                self.assertAlmostEqual(q[-1][0], fim, delta=0.0011)   # a copia do quadro-chave seguinte
                copias += 1
            soma += len(q)
            # imagem e som juntos dentro do capitulo
            fl, bi = D.flashes(final), D.bipes(final, 0)
            for x, y in zip(fl, bi):
                self.assertAlmostEqual(x, y, delta=0.0011)
        self.assertEqual(copias, 2)                             # GOP aberto: so 1 quadro repetido por corte
        self.assertEqual(soma - copias, total)                  # nenhum quadro perdido
        disco = self.disco.caminho_clipe("00001")
        self.assertEqual(sum(amostras(r[1]) for r in res), amostras(disco))   # nenhuma amostra perdida nem repetida

    def test_gop_fechado(self):
        res = self.gerar("00001", "fechado", lpcm="flac")
        self.assertEqual(len(res), 3)
        soma = sum(len(quadros(r[1])) for r in res)
        self.assertEqual(soma, 8 * 25)                          # sem repetir nada
        for r in res:
            s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(r[1])],
                                          stdout=subprocess.PIPE, check=True).stdout)
            self.assertEqual([x["codec_name"] for x in s["streams"]], ["h264", "flac", "ac3"])
        self.assertEqual(sum(amostras(r[1]) for r in res), amostras(self.disco.caminho_clipe("00002")))
        self.assertEqual([round(r[0].origem_s, 3) for r in res][1:], [903.0, 906.0])

    def test_capitulo_que_atravessa_clipes(self):
        res = self.gerar("00002", "atravessa")
        self.assertEqual([type(r[0]).__name__ for r in res], ["Corte", "Plano", "Corte"])
        self.assertEqual(len(res), 3)

    def test_conferencia_pega_troca(self):
        pl = self.disco.playlist("00000")
        cortes = core.planejar_capitulos(self.disco, pl, self.tmp / "troca", None, core.Opcoes(por_capitulo=True),
                                         self.f)
        parciais = [core.remuxar_corte(c, self.f)[0] for c in cortes]
        conf = core.conferir_cortes(cortes, [parciais[0], parciais[2], parciais[1]], self.f)
        self.assertTrue(all(x[1] for x in conf[1]))
        self.assertFalse(conf[2][0][1])
        self.assertFalse(conf[3][0][1])


@unittest.skipUnless(D.tem_ffmpeg(), "precisa do FFmpeg")
class TestISOdoTsMuxer(unittest.TestCase):
    """ISO feita pelo tsMuxeR como as de coletaneas de videoclipes: MPEG-2 480i, LPCM, capitulos (um fora do
    quadro-chave), lida direto da ISO."""

    def test_capitulos_da_iso(self):
        tmp = Path(tempfile.mkdtemp(prefix="eternalremux_iso_cap_"))
        try:
            iso = tmp / "MPEG2 TESTE.iso"
            with gzip.open(Path(__file__).resolve().parent / "amostras" / "mpeg2_480i_capitulos.iso.gz") as f, \
                    open(iso, "wb") as g:
                shutil.copyfileobj(f, g)
            d = bd.abrir(iso)
            try:
                f = core.achar_ferramentas()
                res = core.executar(d, d.playlists, tmp / "saida", core.Opcoes(por_capitulo=True), f, lambda t: None)
                self.assertEqual(len(res), 3)
                self.assertTrue(all(r[2] for r in res), [r[3] for r in res])
                self.assertEqual([round(r[0].ini.t - 600, 3) if r[0].ini else None for r in res], [None, 2.002, 5.005])
                soma = sum(len(quadros(r[1])) for r in res)
                copias = sum(1 for r in res if r[0].fim is not None and r[0].fim.fim_lideres is not None)
                self.assertEqual(soma - copias, len(quadros(d.caminho_clipe("00000"))))
                self.assertEqual(sum(amostras(r[1]) for r in res), amostras(d.caminho_clipe("00000")))
            finally:
                d.fechar()
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


@unittest.skipUnless(D.tem_ffmpeg(), "precisa do FFmpeg")
class TestMesmoVideo(unittest.TestCase):
    def test_copia_e_quase_copia(self):
        tmp = Path(tempfile.mkdtemp(prefix="eternalremux_igual_"))
        try:
            r = D.preparar_pastas(tmp / "d")
            st = r / "BDMV" / "STREAM"
            D.gerar_clipe(st / "00012.m2ts", 12, duracao=40, inicio=600.0, audio=("lpcm16",), tamanho="160x120")
            shutil.copy(st / "00012.m2ts", st / "00038.m2ts")
            b = bytearray((st / "00012.m2ts").read_bytes())
            b[len(b) // 2 + 1000] ^= 0xFF                       # mesmo tamanho, um byte diferente
            (st / "00039.m2ts").write_bytes(bytes(b))
            fx = D.faixas_stn(("lpcm16",))
            for n in ("00012", "00038", "00039"):
                D.salvar_mpls(r, n, D.mpls([{"clipe": n, "entrada": D.T(600), "saida": D.T(640), "faixas": fx}]))
            res = {a.playlist.nome: a for a in bd.analisar(bd.abrir(r))}
            self.assertTrue(res["00012"].recomendada)
            self.assertFalse(res["00038"].recomendada)
            self.assertIn("igual à 00012", res["00038"].nota)
            self.assertTrue(res["00039"].recomendada)            # um byte diferente: e outro video
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
