# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""A janela, sem tela (QT_QPA_PLATFORM=offscreen): abrir o disco, marcar, renomear e gerar."""
import os
import shutil
import tempfile
import time
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
try:
    from PySide6.QtCore import Qt, QEvent, QSettings
    from PySide6.QtWidgets import QApplication, QMessageBox
    TEM_QT = True
except ImportError:
    TEM_QT = False

from tests import disco as D


@unittest.skipUnless(TEM_QT and D.tem_ffmpeg(), "precisa do PySide6 e do FFmpeg")
class TestJanela(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="eternalremux_janela_"))
        QSettings.setDefaultFormat(QSettings.IniFormat)
        QSettings.setPath(QSettings.IniFormat, QSettings.UserScope, str(cls.tmp / "opcoes"))
        cls.app = QApplication.instance() or QApplication([])
        cls.raiz = D.disco_padrao(cls.tmp / "Disco da Janela")
        import EternalRemux_gui as gui
        cls.gui = gui
        cls.avisos = []
        QMessageBox.information = staticmethod(lambda *a, **k: cls.avisos.append(a[2]) or QMessageBox.Ok)
        QMessageBox.warning = staticmethod(lambda *a, **k: cls.avisos.append(a[2]) or QMessageBox.Ok)
        QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.Yes)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def esperar(self, cond, limite=180):
        fim = time.time() + limite
        while time.time() < fim:
            QApplication.processEvents()
            if cond():
                return
            time.sleep(0.02)
        self.fail("demorou demais")

    def test_abrir_e_gerar(self):
        j = self.gui.Janela()
        j.show()
        try:
            self.assertFalse(j.bt_gerar.isEnabled())               # nada aberto ainda
            j.abrir(str(self.raiz))
            self.esperar(lambda: j.disco is not None and not j._ocupado)
            self.assertTrue(j.bt_gerar.isEnabled())                # (na 1.1 ficava desativado: nada acontecia)
            self.assertEqual(j.tabela.rowCount(), 8)
            marcadas = [j.tabela.item(r, self.gui.COL_PL).text() for r in range(j.tabela.rowCount())
                        if j.tabela.item(r, self.gui.COL_MARCA).checkState() == Qt.Checked]
            self.assertEqual(marcadas, ["00000"])                # o resto e curto ou repetido neste disco
            j.tabela.item(4, self.gui.COL_MARCA).setCheckState(Qt.Checked)     # 00004 tambem
            j.tabela.item(0, self.gui.COL_NOME).setText("Assistir tudo: versão 1")
            self.assertIn("2 marcadas", j.lbl_soma.toolTip())
            j.ed_pasta.setText(str(self.tmp / "saida"))
            j.rb_playlist.setChecked(True)                        # um MKV por playlist
            self.assertIn("vai gerar 2 arquivos", j.lbl_soma.toolTip())
            self.avisos.clear()
            j.bt_gerar.click()                                     # clique de verdade
            self.esperar(lambda: not j._ocupado and self.avisos)
            self.assertTrue(self.avisos[0].startswith("Pronto!"), self.avisos)
            nomes = sorted(p.name for p in (self.tmp / "saida").iterdir())
            self.assertEqual(nomes, ["Assistir tudo versão 1.mkv", "Disco da Janela - 00004.mkv",
                                     "Disco da Janela - EternalRemux.txt"])
            rel = (self.tmp / "saida" / "Disco da Janela - EternalRemux.txt").read_text("utf-8")
            self.assertEqual(rel.count("Resultado:"), 2)
            self.assertNotIn("FALHOU", rel)
            # o padrao: um MKV por capitulo (00000 tem 3 capitulos, 00004 tem 2)
            j.rb_capitulo.setChecked(True)
            self.assertIn("vai gerar 5 arquivos", j.lbl_soma.toolTip())
            j.ed_pasta.setText(str(self.tmp / "capitulos"))
            self.avisos.clear()
            j.bt_gerar.click()                                     # clique de verdade
            self.esperar(lambda: not j._ocupado and self.avisos)
            self.assertTrue(self.avisos[0].startswith("Pronto!"), self.avisos)
            nomes = sorted(p.name for p in (self.tmp / "capitulos").iterdir() if p.suffix == ".mkv")
            self.assertEqual(nomes, ["Assistir tudo versão 1 - 01.mkv", "Assistir tudo versão 1 - 02.mkv",
                                     "Assistir tudo versão 1 - 03.mkv", "Disco da Janela - 00004 - 01.mkv",
                                     "Disco da Janela - 00004 - 02.mkv"])
            registro = j.registro.toPlainText()
            # conta os arquivos de verdade (a 1.1.1 dizia "Gerando 2 arquivo(s)": contava as playlists)
            self.assertIn("Gerando 5 arquivo(s) (os capítulos de 2 playlist(s))", registro)
            self.assertIn("capítulo 02:", registro)             # cada capitulo achado aparece no registro
            self.assertIn("pronto", j.lbl_estado.text())
        finally:
            j.close()
            QApplication.sendPostedEvents(None, QEvent.DeferredDelete)
            QApplication.processEvents()


if __name__ == "__main__":
    unittest.main()
