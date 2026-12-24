# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""Leitor de playlists (.mpls), capitulos, escolha das recomendadas e .md5 — sem FFmpeg."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import EternalRemux_bd as bd
from tests import disco as D

AMOSTRAS = Path(__file__).resolve().parent / "amostras"


def referencia(nome):
    return json.loads((AMOSTRAS / (nome + ".libbluray.json")).read_text("utf-8"))


class TestComLibbluray(unittest.TestCase):
    """O que o EternalRemux le tem que bater com o que a libbluray (players de Blu-ray) le."""

    def conferir(self, nome):
        pl = bd.ler_mpls((AMOSTRAS / (nome + ".mpls")).read_bytes(), nome + ".mpls")
        ref = referencia(nome)
        self.assertEqual(pl.duracao * 2, ref["duration"])             # libbluray conta em 90 kHz
        self.assertEqual(len(pl.itens), len(ref["clips"]))
        for i, (it, c) in enumerate(zip(pl.itens, ref["clips"])):
            self.assertEqual(it.clipe, c["clip"])
            self.assertEqual(it.entrada * 2, c["in"])
            self.assertEqual(it.saida * 2, c["out"])
            self.assertEqual(pl.inicio_do_item(i) * 2, c["start"])
        for grupo, chave in (("video", "video"), ("audio", "audio"), ("legenda", "pg")):
            nossas = [(f.pid, f.codificacao, f.idioma) for f in pl.faixas() if f.grupo == grupo]
            deles = [(s["pid"], s["coding"], s["lang"]) for s in ref["clips"][0][chave]]
            self.assertEqual(nossas, deles, grupo)
        self.assertEqual(pl.angulos, ref["angles"])
        return pl, ref

    def test_tres_clipes_com_emenda(self):
        pl, ref = self.conferir("tsmuxer_3clipes")
        self.assertEqual([c * 2 for c in pl.capitulos()], [c["start"] for c in ref["chapters"]])
        self.assertEqual([it.conexao for it in pl.itens], [1, 6, 6])
        self.assertEqual(pl.capitulos(), [0, 4 * 45000, int(9.5 * 45000)])

    def test_truehd_dts_eac3_pgs(self):
        pl, ref = self.conferir("tsmuxer_truehd")
        self.assertEqual([f.codec for f in pl.faixas()],
                         ["H.264", "Dolby TrueHD", "DTS", "Dolby Digital Plus", "PGS"])
        self.assertIn("TrueHD", pl.resumo_faixas())

    def test_angulos_e_marcas(self):
        pl, ref = self.conferir("escritor_angulos")
        self.assertEqual([c * 2 for c in pl.capitulos(distancia_min=0, folga_fim=0)],
                         [m["start"] for m in ref["marks"] if m["type"] == 1])
        self.assertEqual(pl.clipes(1), ["00002", "00000"])
        self.assertEqual(pl.clipes(2), ["00002", "00001"])
        # a marca de capitulo a 0,2 ms do fim nao vira capitulo
        self.assertEqual(len(pl.capitulos()), 2)


class TestLeitura(unittest.TestCase):
    def test_ida_e_volta(self):
        fx = D.faixas_stn(("lpcm24", "ac3"), ["jpn", "eng"], com_legenda="por")
        dados = D.mpls([{"clipe": "00123", "entrada": D.T(600), "saida": D.T(700), "faixas": fx, "conexao": 5}],
                       [(1, 0, D.T(600)), (1, 0, D.T(650)), (2, 0, D.T(660))])
        pl = bd.ler_mpls(dados, "00042.mpls")
        self.assertEqual(pl.nome, "00042")
        self.assertEqual(pl.duracao, D.T(100))
        self.assertEqual(pl.capitulos(), [0, D.T(50)])
        self.assertEqual([(f.grupo, f.pid, f.idioma) for f in pl.faixas()],
                         [("video", 0x1011, ""), ("audio", 0x1100, "jpn"), ("audio", 0x1101, "eng"),
                          ("legenda", 0x1200, "por")])
        self.assertEqual(pl.itens[0].conexao, 5)

    def test_arquivo_ruim(self):
        with self.assertRaises(bd.ErroMPLS):
            bd.ler_mpls(b"nada disso", "x.mpls")
        bom = (AMOSTRAS / "tsmuxer_3clipes.mpls").read_bytes()
        for corte in (20, 60, 120, 300):
            with self.assertRaises(bd.ErroMPLS):
                bd.ler_mpls(bom[:corte], "cortado.mpls")

    def test_capitulos(self):
        it = {"clipe": "00001", "entrada": D.T(10), "saida": D.T(70), "faixas": []}
        it2 = {"clipe": "00002", "entrada": D.T(500), "saida": D.T(530), "faixas": []}
        # repetida, outra muito perto (0,1 s), a do fim (0,3 s antes), marca de ligacao, item inexistente
        marcas = [(1, 0, D.T(12)), (1, 0, D.T(12)), (1, 0, D.T(12.1)), (1, 0, D.T(40)), (2, 0, D.T(41)),
                  (1, 1, D.T(500)), (1, 1, D.T(529.7)), (1, 7, D.T(1))]
        pl = bd.ler_mpls(D.mpls([it, it2], marcas))
        # 2 s (a repetida e a de 2,1 s somem), 30 s, 60 s (inicio do 2o item); o 0 entra no comeco
        self.assertEqual(pl.capitulos(), [0, D.T(2), D.T(30), D.T(60)])
        self.assertEqual(bd.formatar_tempo(D.T(3725)), "1:02:05")
        self.assertEqual(bd.formatar_tempo(D.T(1.5), 3), "0:00:01.500")

    def test_primeiro_capitulo_perto_do_comeco(self):
        it = {"clipe": "00001", "entrada": D.T(10), "saida": D.T(70), "faixas": []}
        pl = bd.ler_mpls(D.mpls([it], [(1, 0, D.T(10.1)), (1, 0, D.T(30))]))
        self.assertEqual(pl.capitulos(), [0, D.T(20)])


def _pl(nome, itens):
    return bd.ler_mpls(D.mpls([dict(clipe=c, entrada=D.T(a), saida=D.T(b), faixas=[], angulos=ang)
                               for c, a, b, ang in itens]), nome + ".mpls")


class TestEscolha(unittest.TestCase):
    def test_recomendadas(self):
        pls = [
            _pl("00000", [("00001", 0, 300, []), ("00002", 0, 200, [])]),        # assistir tudo
            _pl("00001", [("00001", 0, 300, [])]),                              # ja esta na 00000
            _pl("00002", [("00002", 0, 200, [])]),
            _pl("00003", [("00001", 0, 300, []), ("00002", 0, 200, [])]),        # igual a 00000
            _pl("00004", [("00005", 0, 400, [])]),                              # extra com conteudo proprio
            _pl("00005", [("00009", 0, 10, [])]),                               # vinheta
            _pl("00006", [("00007", 0, 900, [])]),                              # clipe que falta
            _pl("00007", [("00001", 250, 300, []), ("00008", 0, 100, [])]),     # metade nova
            _pl("00008", [("00010", 0, 300, ["00011"])]),                       # angulos
        ]
        res = {a.playlist.nome: a for a in bd.analisar(pls, 30, ausentes=lambda p: ["00007"] if p.nome == "00006"
                                                         else [])}
        self.assertTrue(res["00000"].recomendada)
        self.assertFalse(res["00001"].recomendada)
        self.assertEqual(res["00001"].nota, "já está na 00000")
        self.assertEqual(res["00003"].nota, "igual à 00000")
        self.assertTrue(res["00004"].recomendada)
        self.assertFalse(res["00005"].recomendada)
        self.assertTrue(res["00005"].nota.startswith("curta"))
        self.assertTrue(res["00006"].nota.startswith("falta"))
        self.assertTrue(res["00007"].recomendada)
        self.assertEqual(res["00007"].conteudo_novo, D.T(100))
        self.assertTrue(res["00008"].recomendada)
        self.assertIn("2 ângulos", res["00008"].nota)

    def test_disco_so_com_coisa_curta(self):
        pls = [_pl("00000", [("00001", 0, 10, [])]), _pl("00001", [("00002", 0, 20, [])])]
        res = bd.analisar(pls, 30)
        self.assertEqual([a.recomendada for a in res], [False, True])


class TestMD5(unittest.TestCase):
    def test_formatos(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            iso = t / "PFVA BLU 1 REVA.iso"
            iso.write_bytes(b"conteudo")
            self.assertEqual(bd.md5_esperado(iso), (None, None))
            (t / "PFVA BLU 1 REVA.md5").write_text("2BFEE6E1A5FC1C5B67FE14A4B04A2C17 *PFVA BLU 1 REVA.iso\n")
            h, arq = bd.md5_esperado(iso)
            self.assertEqual(h, "2bfee6e1a5fc1c5b67fe14a4b04a2c17")
            self.assertEqual(arq.name, "PFVA BLU 1 REVA.md5")
            (t / "PFVA BLU 1 REVA.md5").write_text("2bfee6e1a5fc1c5b67fe14a4b04a2c17\n")
            self.assertEqual(bd.md5_esperado(iso)[0], "2bfee6e1a5fc1c5b67fe14a4b04a2c17")
            (t / "PFVA BLU 1 REVA.md5").unlink()
            (t / "todos.md5").write_text("11111111111111111111111111111111 *outro.iso\n"
                                         "22222222222222222222222222222222 *pfva blu 1 reva.iso\n")
            self.assertEqual(bd.md5_esperado(iso)[0], "2" * 32)
            self.assertEqual(bd.calcular_md5(iso), hashlib.md5(b"conteudo").hexdigest())


if __name__ == "__main__":
    unittest.main()
