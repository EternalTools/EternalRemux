# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""Leitura direta da ISO (UDF 2.50 com particao de metadados, como nos Blu-rays) — sem FFmpeg."""
import gzip
import hashlib
import json
import shutil
import struct
import tempfile
import unittest
from pathlib import Path

import EternalRemux_bd as bd
import EternalRemux_udf as udf

AMOSTRAS = Path(__file__).resolve().parent / "amostras"


class TestISO(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="eternalremux_teste_"))
        cls.iso = cls.tmp / "Mini Disco (2026).iso"
        with gzip.open(AMOSTRAS / "mini.iso.gz", "rb") as f, open(cls.iso, "wb") as g:
            shutil.copyfileobj(f, g)
        cls.esperado = json.loads((AMOSTRAS / "mini.esperado.json").read_text("utf-8"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_estrutura(self):
        iso = udf.ISO(self.iso)
        try:
            self.assertEqual(sorted(iso.listar("BDMV")), sorted(self.esperado["bdmv"]))
            self.assertEqual(iso.listar("bdmv/stream"), ["00000.m2ts"])           # sem ligar para maiusculas
            self.assertTrue(iso.eh_pasta("BDMV/PLAYLIST"))
            self.assertFalse(iso.existe("BDMV/STREAM/99999.m2ts"))
            self.assertEqual(iso.nome_real("bdmv/stream/00000.M2TS"), "BDMV/STREAM/00000.m2ts")
            self.assertTrue(any(m[0] == "metadados" for m in iso.mapas))           # UDF 2.50 de verdade
        finally:
            iso.fechar()

    def test_bytes_identicos(self):
        """Os bytes tirados da ISO sao os mesmos que o tsMuxeR gravou numa pasta."""
        iso = udf.ISO(self.iso)
        try:
            self.assertEqual(hashlib.md5(iso.ler("BDMV/PLAYLIST/00000.mpls")).hexdigest(), self.esperado["mpls_md5"])
            trechos = iso.trechos("BDMV/STREAM/00000.m2ts")
            self.assertEqual(len(trechos), 1)
            ini, tam = trechos[0]
            self.assertEqual(tam, self.esperado["m2ts_tamanho"])
            with open(self.iso, "rb") as f:
                f.seek(ini)
                self.assertEqual(hashlib.md5(f.read(tam)).hexdigest(), self.esperado["m2ts_md5"])
            url = udf.url_ffmpeg(self.iso, trechos)
            self.assertTrue(url.startswith("subfile,,start,%d,end,%d,,:" % (ini, ini + tam)))
        finally:
            iso.fechar()

    def test_abrir_disco(self):
        mensagens = []
        d = bd.abrir(self.iso, mensagens.append)
        try:
            self.assertEqual(d.fonte.tipo, "iso")
            self.assertIsNone(d.montagem)
            self.assertEqual(d.nome, "Mini Disco (2026)")
            self.assertEqual([p.nome for p in d.playlists], ["00000"])
            self.assertTrue(d.caminho_clipe("00000").startswith("subfile,"))
            self.assertEqual(d.tamanho_clipe("00000"), self.esperado["m2ts_tamanho"])
            self.assertEqual(d.clipes_picados(), [])
            self.assertIn("sem montar", " ".join(mensagens))
            pl = d.playlists[0]
            self.assertEqual(pl.capitulos(), [0, 45000])
            self.assertEqual([f.idioma for f in pl.faixas() if f.grupo != "video"], ["por", "eng", "por"])
        finally:
            d.fechar()

    def test_url_em_pedacos(self):
        """Trecho grande vai em pedacos (o subfile do FFmpeg 8/9 erra as contas acima de 2 GiB)."""
        url = udf.url_trecho("D:\\PF\\x.iso", 917504, 917504 + 5_000_000_000)
        partes = url[len("concat:"):].split("|")
        self.assertTrue(url.startswith("concat:subfile,,start,917504,end,"))
        self.assertEqual(len(partes), 5)                                     # 4 de 1 GiB + o resto
        self.assertTrue(all(p.endswith(",,:D:/PF/x.iso") for p in partes))
        self.assertEqual(udf.trecho_da_url(url), ("D:/PF/x.iso", 917504, 917504 + 5_000_000_000))
        pequeno = udf.url_trecho("/a/b.m2ts", 192, 1000)
        self.assertEqual(pequeno, "subfile,,start,192,end,1000,,:/a/b.m2ts")
        self.assertEqual(udf.trecho_da_url(pequeno), ("/a/b.m2ts", 192, 1000))
        self.assertIsNone(udf.trecho_da_url("/a/b.m2ts"))
        # pedacos que nao sao continuos nao viram um trecho
        self.assertIsNone(udf.trecho_da_url("concat:subfile,,start,0,end,10,,:/a|subfile,,start,11,end,20,,:/a"))

    def test_iso_que_nao_e_udf(self):
        ruim = self.tmp / "ruim.iso"
        ruim.write_bytes(b"\0" * (300 * 2048))
        with self.assertRaises(udf.ErroUDF):
            udf.ISO(ruim)

    def test_iso_cortada(self):
        cortada = self.tmp / "cortada.iso"
        cortada.write_bytes(self.iso.read_bytes()[:257 * 2048])
        with self.assertRaises((udf.ErroUDF, OSError)):
            i = udf.ISO(cortada)
            i.listar("BDMV")
            i.ler("BDMV/PLAYLIST/00000.mpls")

    def test_soma_do_descritor(self):
        b = bytearray(16)
        struct.pack_into("<H", b, 0, 2)
        b[4] = (sum(b[0:4]) + sum(b[5:16])) & 0xFF
        self.assertTrue(udf._tag_ok(bytes(b)))
        b[6] = 9
        self.assertFalse(udf._tag_ok(bytes(b)))


if __name__ == "__main__":
    unittest.main()
