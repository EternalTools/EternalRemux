# SPDX-License-Identifier: MIT
# EternalRemux - Copyright (C) 2026 Moguel0818 e colaboradores / and contributors
# -*- coding: utf-8 -*-
"""
EternalRemux - interface grafica: Blu-ray (ISO, pasta ou unidade) -> MKV sem perdas.

  1. Abrir a ISO (lida direto, sem montar) ou a pasta/unidade do disco. Arrastar para a janela tambem vale.
  2. A tabela mostra as playlists; as recomendadas (todo o conteudo, sem repetir) ja vem marcadas.
     A coluna "Nome do arquivo" pode ser editada (duplo clique).
  3. Gerar MKV: confere o MD5 da ISO (se houver .md5 ao lado), monta e confere cada MKV com o disco.
     Padrao: um MKV por capitulo (cada videoclipe num arquivo); tambem por playlist ou por .m2ts.

Nucleo: EternalRemux_core.py (FFmpeg) e EternalRemux_bd.py (playlists, ISO). Requisitos: Python 3.9+, PySide6,
FFmpeg 5 ou mais novo.
"""
import html
import os
import re
import sys
import threading
import time
import traceback
from pathlib import Path
from EternalRemux_idioma import _t, seletor_de_idioma

try:
    from PySide6.QtCore import Qt, QEvent, QObject, QSettings, QTimer, Signal, QUrl
    from PySide6.QtGui import QColor, QDesktopServices, QIcon, QPalette
    from PySide6.QtWidgets import (QAbstractItemView, QApplication, QButtonGroup, QCheckBox, QComboBox,
                                   QFileDialog, QGridLayout, QGroupBox, QHBoxLayout, QHeaderView, QLabel,
                                   QLineEdit, QMainWindow, QMessageBox, QPlainTextEdit, QProgressBar,
                                   QPushButton, QRadioButton, QTabWidget, QTableWidget, QTableWidgetItem,
                                   QVBoxLayout, QWidget)
except ImportError:
    print(_t("Falta o PySide6:   python -m pip install PySide6"))
    sys.exit(1)

VERSAO_ARQUIVOS = "1.2"
ARQUIVOS = ("EternalRemux_gui.py", "EternalRemux_core.py", "EternalRemux_bd.py", "EternalRemux_udf.py")
ERRO_ARQUIVOS = None
core = bd = udf = None
try:
    import EternalRemux_udf as udf
    import EternalRemux_bd as bd
    import EternalRemux_core as core
    for _m, _v in ((udf, "VERSAO_UDF"), (bd, "VERSAO_BD"), (core, "VERSAO")):
        if getattr(_m, _v, None) != VERSAO_ARQUIVOS:
            raise ImportError(_t("%s (versão %s) / EternalRemux_gui.py (%s): %s") % (
                os.path.basename(_m.__file__), getattr(_m, _v, "?"), VERSAO_ARQUIVOS, _m.__file__))
except Exception as _e:                      # mostra o problema na janela em vez de fechar sem explicar
    ERRO_ARQUIVOS = str(_e)

NOME_APP = "EternalRemux"
VERSAO = VERSAO_ARQUIVOS
COL_MARCA, COL_PL, COL_DUR, COL_CLIPES, COL_CAP, COL_TAM, COL_FAIXAS, COL_NOME, COL_NOTA = range(9)


def tamanho_texto(b):
    # (aqui mesmo, e nao do EternalRemux_bd: a janela tem que abrir para avisar quando faltam arquivos ou eles
    # sao de versoes diferentes)
    if b >= 1e9:
        return "%.2f GB" % (b / 1e9)
    if b >= 1e6:
        return "%.0f MB" % (b / 1e6)
    return "%.0f kB" % (b / 1e3)


def tempo_texto(s):
    """Segundos -> '45 s', '12 min 05 s', '1 h 03 min'."""
    s = int(s)
    if s < 60:
        return "%d s" % s
    if s < 3600:
        return "%d min %02d s" % (s // 60, s % 60)
    return "%d h %02d min" % (s // 3600, s // 60 % 60)


class Ponte(QObject):
    """Leva as mensagens da tarefa em segundo plano para a janela (sinais do Qt sao seguros entre threads)."""
    msg = Signal(str)
    prog = Signal(float, str)
    fim = Signal(object)
    erro = Signal(str)


# ---------- textos minimos (igual em todos os apps EternalTools): rotulo curto na tela, detalhe no hover
def ui_dica(texto):
    """Tooltip que quebra linha: o Qt so quebra texto rico."""
    t = texto or ""
    if not t or re.search(r"<(b|br|i|span|p|h\d|a|div|qt|table)\b", t):
        return t
    return "<qt>%s</qt>" % html.escape(t, quote=False).replace("\n", "<br>")


def ui_curto(w, texto, detalhe=""):
    """Texto curto no widget; o texto completo vai para o hover e para o leitor de tela."""
    (w.setTitle if hasattr(w, "setTitle") else w.setText)(texto)
    w.setToolTip(ui_dica(detalhe))
    w.setAccessibleName(re.sub(r"<[^>]+>", " ", detalhe).strip() if detalhe else "")
    return w


def ui_rotulo(texto, detalhe=""):
    """Rotulo de formulario (QLabel) curto, com o completo no hover."""
    return ui_curto(QLabel(), texto, detalhe)


def ui_opcao(cb, texto, dado=None, detalhe=""):
    """Item curto num QComboBox, com o completo no hover do item."""
    cb.addItem(texto, dado)
    if detalhe:
        cb.setItemData(cb.count() - 1, ui_dica(detalhe), Qt.ItemDataRole.ToolTipRole)


def ui_info(detalhe):
    """O lugar de um paragrafo de explicacao: so um "i" com o texto no hover."""
    lb = ui_curto(QLabel(), "ⓘ", detalhe)
    lb.setStyleSheet("color:#9aa0b4;")
    return lb


def aba_registro(abas, indice, log, nome=_t("Registro")):
    """A aba do registro mostra quantas linhas tem (o texto todo fica dentro dela)."""
    def conta(*_):
        n = 0 if log.document().isEmpty() else log.document().blockCount()
        abas.setTabText(indice, "%s · %d" % (nome, n) if n else nome)
    log.document().blockCountChanged.connect(conta)
    conta()


class Janela(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("%s %s" % (NOME_APP, VERSAO))
        self.resize(1180, 720)
        self.setAcceptDrops(True)
        # Ao fechar, o Qt apaga a janela na hora. Sem isso o Python so a apagaria na saida do programa (as
        # funcoes ligadas aos botoes guardam a janela), no meio da limpeza do Qt, e o PySide pode travar.
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.cfg = QSettings(NOME_APP, NOME_APP)
        self.ferr = core.achar_ferramentas({"ffmpeg": self.cfg.value("ffmpeg", ""),
                                            "ffprobe": self.cfg.value("ffprobe", "")}) if core else None
        self.disco = None
        self.caminho = None
        self.analise = []
        self.cancelar = None
        self._pontes = []
        self._ocupado = False
        self._md5_ok = None              # None = nao conferido; True/False = resultado
        self._inicio = time.monotonic()  # quando a tarefa em segundo plano comecou (tempo decorrido na barra)
        self._texto_estado = ""
        self._fracao = 0.0
        self._relogio = QTimer(self)
        self._relogio.setInterval(1000)
        self._relogio.timeout.connect(self._tique)
        self._montar()
        self._carregar_opcoes()
        QTimer.singleShot(0, self._conferir_ffmpeg)

    # ------------------------------------------------------------ tela
    def _montar(self):
        central = QWidget()
        self.setCentralWidget(central)
        v = QVBoxLayout(central)

        topo = QHBoxLayout()
        self.bt_iso = QPushButton(_t("Abrir ISO…"))
        self.bt_pasta = ui_curto(QPushButton(""), _t("Abrir pasta…"), _t("Abrir pasta ou unidade..."))
        self.bt_iso.clicked.connect(self.escolher_iso)
        self.bt_pasta.clicked.connect(self.escolher_pasta)
        self.lbl_disco = ui_curto(QLabel(""), _t("Sem disco"), _t("Abra uma ISO de Blu-ray (ou arraste para esta janela)."))
        self.lbl_disco.setTextInteractionFlags(Qt.TextSelectableByMouse)
        topo.addWidget(self.bt_iso)
        topo.addWidget(self.bt_pasta)
        topo.addWidget(self.lbl_disco, 1)
        self.cb_idioma = seletor_de_idioma(self, argumentos=lambda: [getattr(self, "caminho", "")])
        topo.addWidget(self.cb_idioma)
        v.addLayout(topo)
        self.lbl_md5 = QLabel("")
        self.lbl_md5.setStyleSheet("color: #999; padding: 0 2px;")
        v.addWidget(self.lbl_md5)

        self.abas = QTabWidget()
        v.addWidget(self.abas, 1)
        pag = QWidget()
        pv = QVBoxLayout(pag)
        self.tabela = QTableWidget(0, 9)
        self.tabela.setHorizontalHeaderLabels(["", "Playlist", _t("Duração"), _t("Clipes"), _t("Cap."), _t("Tamanho"),
                                               _t("Faixas"), _t("Nome"), _t("Nota")])
        self.tabela.verticalHeader().setVisible(False)
        self.tabela.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabela.setEditTriggers(QAbstractItemView.DoubleClicked | QAbstractItemView.EditKeyPressed)
        h = self.tabela.horizontalHeader()
        for c in (COL_MARCA, COL_PL, COL_DUR, COL_CLIPES, COL_CAP, COL_TAM):
            h.setSectionResizeMode(c, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(COL_FAIXAS, QHeaderView.Stretch)
        h.setSectionResizeMode(COL_NOME, QHeaderView.Interactive)
        h.setSectionResizeMode(COL_NOTA, QHeaderView.Interactive)
        self.tabela.setColumnWidth(COL_NOME, 260)
        self.tabela.setColumnWidth(COL_NOTA, 230)
        self.tabela.itemChanged.connect(self._mudou_item)
        pv.addWidget(self.tabela, 1)
        linha = QHBoxLayout()
        self.bt_recomendadas = ui_curto(QPushButton(""), _t("★ Recomendadas"), _t("Marcar as recomendadas"))
        self.bt_todas = ui_curto(QPushButton(""), _t("Todas"), _t("Marcar todas"))
        self.bt_nenhuma = ui_curto(QPushButton(""), _t("Nenhuma"), _t("Desmarcar todas"))
        self.bt_recomendadas.clicked.connect(lambda: self._marcar("rec"))
        self.bt_todas.clicked.connect(lambda: self._marcar("todas"))
        self.bt_nenhuma.clicked.connect(lambda: self._marcar("nenhuma"))
        self.lbl_soma = QLabel("")
        for b in (self.bt_recomendadas, self.bt_todas, self.bt_nenhuma):
            linha.addWidget(b)
        linha.addStretch(1)
        linha.addWidget(self.lbl_soma)
        pv.addLayout(linha)

        op = QGroupBox(_t("Opções"))
        g = QGridLayout(op)
        self.rb_capitulo = ui_curto(QRadioButton(""), _t("Por capítulo"), _t("Um MKV por capítulo (cada videoclipe/música num arquivo)"))
        self.rb_capitulo.setToolTip(
            ui_dica((_t("Um MKV por capítulo (cada videoclipe/música num arquivo)")) + "\n" + (_t("Cada capítulo da playlist vira um MKV, cortado no quadro-chave do capítulo, sem recodificar.\n"
            "Nenhum quadro e nenhuma amostra de som se perdem: o que um capítulo não tem, o vizinho tem.\n"
            "Playlists sem capítulos (ou com um só) saem num arquivo só."))))
        self.rb_playlist = ui_curto(QRadioButton(""), _t("Por playlist"), _t("Um MKV por playlist (o título inteiro, com os capítulos dentro)"))
        self.rb_clipe = ui_curto(QRadioButton(""), _t("Por .m2ts"), _t("Um MKV por arquivo .m2ts (como está gravado no disco)"))
        self.rb_clipe.setToolTip(ui_dica((_t("Um MKV por arquivo .m2ts (como está gravado no disco)")) + "\n" + (_t("Cada arquivo de vídeo do disco (BDMV/STREAM/*.m2ts) inteiro, sem capítulos.\n"
                                 "Num disco em que cada .m2ts é um bloco com vários clipes, sai o bloco inteiro."))))
        self.rb_capitulo.setChecked(True)
        self.grupo_modo = QButtonGroup(op)
        for rb in (self.rb_capitulo, self.rb_playlist, self.rb_clipe):
            self.grupo_modo.addButton(rb)
            rb.toggled.connect(lambda _x: self._somar())
        self.rb_pcm = ui_curto(QRadioButton(""), "PCM", _t("LPCM → PCM (as mesmas amostras do disco)"))
        self.rb_flac = ui_curto(QRadioButton(""), "FLAC", _t("LPCM → FLAC (sem perdas, arquivo menor)"))
        self.rb_pcm.setChecked(True)
        self.grupo_lpcm = QButtonGroup(op)
        self.grupo_lpcm.addButton(self.rb_pcm)
        self.grupo_lpcm.addButton(self.rb_flac)
        self.ck_conferir = ui_curto(QCheckBox(""), _t("Conferir MKV"), _t("Conferir cada MKV com o disco no fim (lê tudo de novo; mais lento)"))
        self.ck_md5 = ui_curto(QCheckBox(""), _t("Conferir MD5"), _t("Conferir o MD5 da ISO antes (quando houver um .md5 ao lado dela)"))
        self.ck_nucleo = ui_curto(QCheckBox(""), _t("Núcleo AC-3"), _t("Manter o núcleo AC-3 que vem junto do Dolby TrueHD"))
        for ck in (self.ck_conferir, self.ck_md5, self.ck_nucleo):
            ck.setChecked(True)
        self.cb_angulo = QComboBox()
        self.cb_angulo.addItems([_t("Ângulo 1")])
        self.cb_angulo.setEnabled(False)
        g.addWidget(self.rb_capitulo, 0, 0)
        g.addWidget(self.rb_playlist, 1, 0)
        g.addWidget(self.rb_clipe, 2, 0)
        g.addWidget(self.rb_pcm, 0, 1)
        g.addWidget(self.rb_flac, 1, 1)
        g.addWidget(self.cb_angulo, 2, 1)
        g.addWidget(self.ck_conferir, 3, 0)
        g.addWidget(self.ck_md5, 3, 1)
        g.addWidget(self.ck_nucleo, 4, 0)
        pv.addWidget(op)

        saida = QHBoxLayout()
        saida.addWidget(ui_rotulo(_t("Saída:"), _t("Pasta dos MKV")))
        self.ed_pasta = QLineEdit()
        bt = QPushButton(_t("Escolher…"))
        bt.clicked.connect(self.escolher_saida)
        self.bt_abrir_saida = QPushButton(_t("Abrir"))
        self.bt_abrir_saida.setToolTip(_t("Abrir a pasta dos MKV"))
        self.bt_abrir_saida.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(
            self.ed_pasta.text())))
        saida.addWidget(self.ed_pasta, 1)
        saida.addWidget(bt)
        saida.addWidget(self.bt_abrir_saida)
        pv.addLayout(saida)
        self.abas.addTab(pag, "Playlists")

        self.registro = QPlainTextEdit()
        self.registro.setReadOnly(True)
        self.registro.setMaximumBlockCount(20000)
        self.abas.addTab(self.registro, _t("Registro"))
        aba_registro(self.abas, 1, self.registro)

        baixo = QHBoxLayout()
        self.bt_gerar = QPushButton(_t("Gerar"))
        self.bt_gerar.setToolTip(_t("Gerar os MKV"))
        self.bt_gerar.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 18px; }"
                                    "QPushButton:disabled { color: #6e6e6e; }")
        self.bt_gerar.clicked.connect(self.gerar)
        self.bt_cancelar = QPushButton(_t("Cancelar"))
        self.bt_cancelar.clicked.connect(self.cancelar_tarefa)
        self.bt_cancelar.setEnabled(False)
        self.barra = QProgressBar()
        self.barra.setRange(0, 1000)
        self.barra.setTextVisible(False)
        self.lbl_estado = QLabel("")
        self.lbl_estado.setMinimumWidth(260)
        baixo.addWidget(self.bt_gerar)
        baixo.addWidget(self.bt_cancelar)
        baixo.addWidget(self.barra, 1)
        baixo.addWidget(self.lbl_estado)
        v.addLayout(baixo)
        self._atualizar_botoes()

    def _carregar_opcoes(self):
        c = self.cfg
        self.ed_pasta.setText(c.value("pasta_saida", ""))
        self.rb_flac.setChecked(c.value("lpcm", "pcm") == "flac")
        modo = c.value("modo2", "capitulo")
        {"clipe": self.rb_clipe, "playlist": self.rb_playlist}.get(modo, self.rb_capitulo).setChecked(True)
        self.ck_conferir.setChecked(c.value("conferir", "1") == "1")
        self.ck_md5.setChecked(c.value("md5", "1") == "1")
        self.ck_nucleo.setChecked(c.value("nucleo", "1") == "1")

    def _salvar_opcoes(self):
        c = self.cfg
        c.setValue("pasta_saida", self.ed_pasta.text())
        c.setValue("lpcm", "flac" if self.rb_flac.isChecked() else "pcm")
        c.setValue("modo2", self.modo())
        c.setValue("conferir", "1" if self.ck_conferir.isChecked() else "0")
        c.setValue("md5", "1" if self.ck_md5.isChecked() else "0")
        c.setValue("nucleo", "1" if self.ck_nucleo.isChecked() else "0")

    def log(self, texto):
        self.registro.appendPlainText(texto)

    def _conferir_ffmpeg(self):
        if not core:
            return
        problema = core.conferir_ffmpeg(self.ferr)
        if problema:
            self.log(problema)
            QMessageBox.warning(self, NOME_APP, problema)
        else:
            self.log("%s %s — %s" % (NOME_APP, VERSAO, core.versao_texto(self.ferr)))

    def _atualizar_botoes(self):
        livre = not self._ocupado
        for b in (self.bt_iso, self.bt_pasta, self.bt_recomendadas, self.bt_todas, self.bt_nenhuma):
            b.setEnabled(livre)
        self.bt_gerar.setEnabled(livre and self.disco is not None)
        self.bt_cancelar.setEnabled(self._ocupado)

    # ------------------------------------------------------------ tarefas em segundo plano
    def _em_fundo(self, fn, ao_fim, texto):
        self._ocupado = True
        self._atualizar_botoes()
        self.cancelar = threading.Event()
        ponte = Ponte()
        self._pontes.append(ponte)
        ponte.msg.connect(self.log)
        ponte.prog.connect(self._progresso)
        self.lbl_estado.setText(texto)
        self.barra.setValue(0)
        self._inicio = time.monotonic()
        self._texto_estado = texto
        self._fracao = 0.0
        self._relogio.start()

        def terminou(res, erro=None):
            self._ocupado = False
            self._relogio.stop()
            if ponte in self._pontes:
                self._pontes.remove(ponte)
            try:
                ao_fim(res, erro)
            finally:
                # so depois do ao_fim: e ele que guarda o disco aberto (antes disso o "Gerar MKV" ficava
                # desativado, porque ainda nao havia disco)
                self._atualizar_botoes()
        ponte.fim.connect(lambda r: terminou(r))
        ponte.erro.connect(lambda e: terminou(None, e))
        cancelar = self.cancelar

        def alvo():
            try:
                ponte.fim.emit(fn(ponte.msg.emit, lambda x, t="": ponte.prog.emit(float(x), t), cancelar))
            except (core.Cancelado, InterruptedError):
                ponte.erro.emit("__cancelado__")
            except Exception as e:
                ponte.erro.emit("%s\n\n%s" % (e, traceback.format_exc()))
        threading.Thread(target=alvo, daemon=True).start()

    def _progresso(self, x, texto):
        self._fracao = max(0.0, min(1.0, x))
        self.barra.setValue(int(self._fracao * 1000))
        if texto:
            self._texto_estado = texto
        self._tique()

    def _tique(self):
        """Texto do estado com o tempo decorrido (o relogio anda a cada segundo: da para ver que nao travou)."""
        if self._ocupado and self._texto_estado:
            self.lbl_estado.setText("%s — %d%% — %s" % (self._texto_estado, int(self._fracao * 100),
                                                         tempo_texto(time.monotonic() - self._inicio)))

    def cancelar_tarefa(self):
        if self.cancelar is not None:
            self.cancelar.set()
            self.lbl_estado.setText(_t("cancelando..."))

    def _erro(self, erro, titulo):
        if erro == "__cancelado__":
            self.log(_t("Cancelado."))
            self.lbl_estado.setText(_t("cancelado"))
            return
        resumo = erro.split("\n\n")[0]
        self.log(_t("ERRO: ") + erro)
        self.lbl_estado.setText(_t("erro"))
        caixa = QMessageBox(QMessageBox.Critical, NOME_APP, titulo + "\n\n" + resumo, parent=self)
        caixa.setDetailedText(erro)
        caixa.exec()

    # ------------------------------------------------------------ abrir
    def escolher_iso(self):
        ini = self.cfg.value("pasta_iso", "")
        arq, _ = QFileDialog.getOpenFileName(self, _t("Abrir ISO de Blu-ray"), ini, _t("Imagem de disco (*.iso *.img);;"
                                             "Todos os arquivos (*)"))
        if arq:
            self.cfg.setValue("pasta_iso", os.path.dirname(arq))
            self.abrir(arq)

    def escolher_pasta(self):
        pasta = QFileDialog.getExistingDirectory(self, _t("Pasta do Blu-ray (com BDMV) ou unidade"),
                                                 self.cfg.value("pasta_iso", ""))
        if pasta:
            self.abrir(pasta)

    def escolher_saida(self):
        pasta = QFileDialog.getExistingDirectory(self, _t("Pasta para os MKV"), self.ed_pasta.text())
        if pasta:
            self.ed_pasta.setText(pasta)

    def dragEnterEvent(self, ev):
        if ev.mimeData().hasUrls() and not self._ocupado:
            ev.acceptProposedAction()

    def dropEvent(self, ev):
        urls = [u.toLocalFile() for u in ev.mimeData().urls() if u.isLocalFile()]
        if urls:
            self.abrir(urls[0])

    def abrir(self, caminho):
        if self._ocupado:
            return
        self._fechar_disco()
        self.caminho = Path(caminho)
        self._md5_ok = None
        self.lbl_md5.setText("")
        self.log("")
        self.log(_t("Abrindo %s...") % caminho)

        def tarefa(msg, prog, cancelar):
            d = bd.abrir(caminho, msg)
            return d, bd.analisar(d)

        def fim(res, erro):
            if erro:
                ui_curto(self.lbl_disco, _t("✗ Não abriu"), _t("Não consegui abrir o disco."))
                self._erro(erro, _t("Não consegui abrir o disco."))
                return
            self.disco, self.analise = res
            self._mostrar_disco()
        self._em_fundo(tarefa, fim, _t("abrindo o disco"))

    def _mostrar_disco(self):
        d = self.disco
        fonte = {"iso": _t("ISO lida direto, sem montar"), "pasta": "pasta"}.get(d.fonte.tipo, d.fonte.tipo)
        if d.montagem is not None:
            fonte = _t("ISO montada pelo sistema (somente leitura)")
        titulo = (" — " + d.titulo) if d.titulo and d.titulo != d.nome else ""
        ui_curto(self.lbl_disco, "<b>%s</b> &nbsp; <span style='color:#999'>%d playlists</span>" % (d.nome, len(d.playlists)),
                 "<b>%s</b>%s<br>%s, %d playlists<br>%s" % (d.nome, titulo, fonte, len(d.playlists), self.caminho))
        for e in d.erros:
            self.log(_t("aviso: ") + e)
        if self.caminho.is_file():
            esperado, arq = bd.md5_esperado(self.caminho)
            ui_curto(self.lbl_md5, "MD5 …" if esperado else _t("sem MD5"),
                     (_t("MD5 da ISO: será conferido com %s ao gerar") % arq.name) if esperado
                     else _t("Sem arquivo .md5 ao lado da ISO."))
        if not self.ed_pasta.text():
            base = self.caminho.parent if self.caminho.is_file() else self.caminho
            self.ed_pasta.setText(str(base))
        angulos = max([a.playlist.angulos for a in self.analise] or [1])
        self.cb_angulo.clear()
        self.cb_angulo.addItems([_t("Ângulo %d") % (i + 1) for i in range(angulos)])
        self.cb_angulo.setEnabled(angulos > 1)
        self._preencher_tabela()
        self.log(_t("Disco aberto: %s (%s)") % (d.nome, d.raiz))
        for linha in core.tabela(d, self.analise):
            self.log("  " + linha)
        self.lbl_estado.setText(_t("pronto"))
        self.abas.setCurrentIndex(0)
        self._atualizar_botoes()

    def _preencher_tabela(self):
        t = self.tabela
        t.blockSignals(True)
        t.setRowCount(0)
        for a in self.analise:
            pl = a.playlist
            r = t.rowCount()
            t.insertRow(r)
            marca = QTableWidgetItem()
            marca.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled | Qt.ItemIsSelectable)
            marca.setCheckState(Qt.Checked if a.recomendada else Qt.Unchecked)
            t.setItem(r, COL_MARCA, marca)
            tam = self.disco.tamanho(pl)
            valores = {COL_PL: pl.nome, COL_DUR: bd.formatar_tempo(pl.duracao), COL_CLIPES: str(len(pl.itens)),
                       COL_CAP: str(len(pl.capitulos())), COL_TAM: tamanho_texto(tam) if tam else "—",
                       COL_FAIXAS: pl.resumo_faixas(), COL_NOTA: ("★" if a.recomendada and not a.nota
                                                                  else a.nota.split(" (")[0])}
            for c, texto in valores.items():
                it = QTableWidgetItem(texto)
                if texto == "★":
                    it.setData(Qt.AccessibleTextRole, "recomendada")
                it.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
                if c in (COL_DUR, COL_CLIPES, COL_CAP, COL_TAM):
                    it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                t.setItem(r, c, it)
            nome = QTableWidgetItem(core.nome_de_arquivo("%s - %s" % (self.disco.nome, pl.nome)))
            nome.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsEditable)
            nome.setToolTip(_t("Duplo clique para mudar o nome do MKV"))
            t.setItem(r, COL_NOME, nome)
            dica = (_t("★ Recomendada\n") if a.recomendada else "") + ("%s\n" % a.nota if a.nota else "") + "Clipes: %s\n%s" % (", ".join(pl.clipes()), pl.resumo_faixas().replace(" | ", "\n"))
            for c in range(t.columnCount()):
                if t.item(r, c) and c != COL_NOME:
                    t.item(r, c).setToolTip(dica)
            if a.repetida_de or (a.nota and not a.recomendada):
                for c in range(t.columnCount()):
                    if t.item(r, c):
                        t.item(r, c).setForeground(QColor(140, 140, 140))
        t.blockSignals(False)
        self._somar()

    def _mudou_item(self, item):
        if item.column() == COL_MARCA:
            self._somar()

    def _marcadas(self):
        linhas = []
        for r, a in enumerate(self.analise):
            it = self.tabela.item(r, COL_MARCA)
            if it and it.checkState() == Qt.Checked:
                nome = self.tabela.item(r, COL_NOME).text().strip() or "%s - %s" % (self.disco.nome, a.playlist.nome)
                linhas.append((a.playlist, core.nome_de_arquivo(nome)))
        return linhas

    def _somar(self):
        if not self.disco:
            self.lbl_soma.setText("")
            return
        marcadas = self._marcadas()
        total = sum(self.disco.tamanho(pl) for pl, _ in marcadas)
        dur = sum(pl.duracao for pl, _ in marcadas)
        arquivos = self._previstos(marcadas)
        ui_curto(self.lbl_soma, "✓ %d · %s · %s → %d MKV" % (
                     len(marcadas), bd.formatar_tempo(dur), tamanho_texto(total), arquivos),
                 _t("%d marcada%s — %s — uns %s — vai gerar %d arquivo%s") % (
                     len(marcadas), "" if len(marcadas) == 1 else "s", bd.formatar_tempo(dur), tamanho_texto(total),
                     arquivos, "" if arquivos == 1 else "s"))

    def _previstos(self, marcadas):
        """Quantos MKV vao sair (no modo por capitulo, um por capitulo de cada playlist marcada)."""
        modo = self.modo()
        if modo == "capitulo":
            return sum(len(core.segmentos_por_capitulo(pl)) for pl, _ in marcadas)
        if modo == "clipe":
            return len({c for pl, _ in marcadas for c in pl.clipes(self.cb_angulo.currentIndex() + 1)})
        return len(marcadas)

    def _marcar(self, modo):
        self.tabela.blockSignals(True)
        for r, a in enumerate(self.analise):
            marcar = {"rec": a.recomendada, "todas": not a.nota.startswith(_t("falta")), "nenhuma": False}[modo]
            self.tabela.item(r, COL_MARCA).setCheckState(Qt.Checked if marcar else Qt.Unchecked)
        self.tabela.blockSignals(False)
        self._somar()

    # ------------------------------------------------------------ gerar
    def modo(self):
        if self.rb_clipe.isChecked():
            return "clipe"
        return "playlist" if self.rb_playlist.isChecked() else "capitulo"

    def opcoes(self):
        return core.Opcoes(lpcm="flac" if self.rb_flac.isChecked() else "pcm", conferir=self.ck_conferir.isChecked(),
                           nucleo_ac3=self.ck_nucleo.isChecked(), angulo=self.cb_angulo.currentIndex() + 1,
                           por_capitulo=self.modo() == "capitulo")

    def gerar(self):
        if not self.disco or self._ocupado:
            return
        problema = core.conferir_ffmpeg(self.ferr)
        if problema:
            QMessageBox.warning(self, NOME_APP, problema)
            return
        marcadas = self._marcadas()
        if not marcadas:
            QMessageBox.information(self, NOME_APP, _t("Marque pelo menos uma playlist."))
            return
        pasta = self.ed_pasta.text().strip()
        if not pasta:
            QMessageBox.information(self, NOME_APP, _t("Escolha a pasta dos MKV."))
            return
        self._salvar_opcoes()
        if self.caminho.is_file() and self.ck_md5.isChecked() and self._md5_ok is None:
            esperado, arq = bd.md5_esperado(self.caminho)
            if esperado:
                self._conferir_md5(esperado, arq, lambda: self._gerar(marcadas, Path(pasta)))
                return
        self._gerar(marcadas, Path(pasta))

    def _conferir_md5(self, esperado, arq, depois):
        self.log(_t("Conferindo o MD5 da ISO com %s (lê a ISO inteira)...") % arq.name)
        iso = str(self.caminho)

        def tarefa(msg, prog, cancelar):
            return bd.calcular_md5(iso, lambda x: prog(x, _t("conferindo o MD5 da ISO")), cancelar)

        def fim(atual, erro):
            if erro:
                self._erro(erro, _t("Não consegui calcular o MD5."))
                return
            self._md5_ok = atual == esperado
            if self._md5_ok:
                self.lbl_md5.setText("<span style='color:#8fd19e'>✓ MD5 %s</span>" % atual)
                self.log(_t("MD5 confere: %s") % atual)
                depois()
                return
            self.lbl_md5.setText(_t("<span style='color:#ff7b72'>✗ MD5 diferente do %s</span>") % arq.name)
            self.log(_t("MD5 DIFERENTE: esperado %s, calculado %s") % (esperado, atual))
            r = QMessageBox.question(self, NOME_APP,
                                     _t("O MD5 da ISO NÃO bate com o %s.\n\nesperado:  %s\ncalculado: %s\n\nA ISO pode "
                                     "estar corrompida (ou o .md5 é de outro arquivo). Gerar os MKV mesmo assim?")
                                     % (arq.name, esperado, atual), QMessageBox.Yes | QMessageBox.No,
                                     QMessageBox.No)
            if r == QMessageBox.Yes:
                depois()
        self._em_fundo(tarefa, fim, _t("conferindo o MD5 da ISO"))

    def _gerar(self, marcadas, pasta):
        op = self.opcoes()
        disco = self.disco
        if self.modo() == "clipe":
            origens = list(dict.fromkeys(c for pl, _ in marcadas for c in pl.clipes(op.angulo)))
            nomes = {c: core.nome_de_arquivo(_t("%s - clipe %s") % (disco.nome, c)) for c in origens}
        else:
            origens = [pl for pl, _ in marcadas]
            nomes = {pl.nome: nome for pl, nome in marcadas}
        rel = core.Relatorio(pasta, disco.nome, self.ferr, str(self.caminho))
        if self._md5_ok is not None:
            rel.add(_t("MD5 da ISO: %s") % (_t("confere") if self._md5_ok else _t("DIFERENTE do .md5")), "")
        self.log("")
        n_arq = self._previstos(marcadas)
        if self.modo() == "capitulo":
            self.log(_t("Gerando %d arquivo(s) (os capítulos de %d playlist(s)) em %s") % (n_arq, len(origens), pasta))
        else:
            self.log(_t("Gerando %d arquivo(s) em %s") % (n_arq, pasta))
        self.abas.setCurrentIndex(1)
        ferr = self.ferr

        def tarefa(msg, prog, cancelar):
            return core.executar(disco, origens, pasta, op, ferr, msg, prog, cancelar, rel, nomes)

        def fim(res, erro):
            if erro:
                self._erro(erro, _t("A geração parou."))
                return
            bons = sum(1 for r in res if r[2])
            self.barra.setValue(1000)
            self.lbl_estado.setText(_t("pronto: %d de %d conferido(s)") % (bons, len(res)) if op.conferir
                                    else _t("pronto: %d arquivo(s)") % len(res))
            texto = "\n".join(("OK   " if r[2] else "ERRO ") + (r[1].name if r[1] else (r[4] or "?")[:200])
                              for r in res)
            self.log(_t("Relatório salvo em %s") % rel.caminho)
            if bons == len(res):
                QMessageBox.information(self, NOME_APP, _t("Pronto!\n\n%s\n\nRelatório: %s") % (texto, rel.caminho.name))
            else:
                QMessageBox.warning(self, NOME_APP, _t("Terminou, mas nem tudo passou na conferência:\n\n%s\n\nVeja a "
                                    "aba Registro e o relatório %s.") % (texto, rel.caminho.name))
        self._em_fundo(tarefa, fim, _t("gerando"))

    # ------------------------------------------------------------ fechar
    def _fechar_disco(self):
        if self.disco is not None:
            try:
                self.disco.fechar()
            except Exception:
                pass
        self.disco = None
        self.analise = []
        self.tabela.setRowCount(0)
        self._atualizar_botoes()

    def closeEvent(self, ev):
        if self._ocupado:
            r = QMessageBox.question(self, NOME_APP, _t("Ainda está trabalhando. Cancelar e fechar?"),
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if r != QMessageBox.Yes:
                ev.ignore()
                return
            self.cancelar_tarefa()
        self._salvar_opcoes()
        self._fechar_disco()
        ev.accept()


# ============================================================ inicio
def tema_escuro(app):
    app.setStyle("Fusion")
    p = QPalette()
    R = QPalette.ColorRole
    p.setColor(R.Window, QColor(37, 37, 38))
    p.setColor(R.WindowText, QColor(225, 225, 225))
    p.setColor(R.Base, QColor(28, 28, 28))
    p.setColor(R.AlternateBase, QColor(36, 36, 38))
    p.setColor(R.ToolTipBase, QColor(50, 50, 50))
    p.setColor(R.ToolTipText, QColor(230, 230, 230))
    p.setColor(R.Text, QColor(225, 225, 225))
    p.setColor(R.Button, QColor(52, 52, 54))
    p.setColor(R.ButtonText, QColor(230, 230, 230))
    p.setColor(R.Highlight, QColor(0, 102, 180))
    p.setColor(R.HighlightedText, QColor(255, 255, 255))
    p.setColor(R.PlaceholderText, QColor(130, 130, 130))
    p.setColor(R.Link, QColor(110, 170, 255))
    # o que esta desativado fica cinza (setColor sem grupo pinta os estados todos iguais)
    G = QPalette.ColorGroup
    for papel in (R.WindowText, R.Text, R.ButtonText):
        p.setColor(G.Disabled, papel, QColor(110, 110, 110))
    p.setColor(G.Disabled, R.Button, QColor(44, 44, 46))
    app.setPalette(p)


def pasta_de_recursos():
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parent


def autoteste(destino=None):
    """
    Confere se o programa abre e se as pecas principais funcionam, sem tela e sem midia. Para testar o .exe:
    `EternalRemux.exe --autoteste resultado.txt`. Devolve 0 se tudo estiver bem.
    """
    linhas, ok = [], [True]

    def passo(nome, fn):
        try:
            linhas.append("OK      %s %s" % (nome, fn() or ""))
        except Exception:
            ok[0] = False
            linhas.append("FALHOU  %s\n%s" % (nome, traceback.format_exc()))

    def arquivos():
        if ERRO_ARQUIVOS:
            raise RuntimeError(ERRO_ARQUIVOS)
        return VERSAO

    def mpls():
        import struct as _s
        # monta uma playlist minima e le de volta (mesmo formato do disco)
        stn = _s.pack(">H", 14 + 16 + 16) + b"\0\0" + bytes([1, 1, 0, 0, 0, 0, 0, 0]) + b"\0" * 4
        stn += _s.pack(">BBH", 9, 1, 0x1011) + b"\0" * 6 + _s.pack(">BBB", 5, 0x1B, 0x63) + b"\0" * 3
        stn += _s.pack(">BBH", 9, 1, 0x1100) + b"\0" * 6 + _s.pack(">BBB", 5, 0x80, 0x31) + b"por"
        item = b"00001M2TS" + _s.pack(">HBII", 1, 0, 27000000, 27270000) + b"\0" * 12 + stn
        corpo = _s.pack(">HHH", 0, 1, 0) + _s.pack(">H", len(item)) + item
        lista = _s.pack(">I", len(corpo)) + corpo
        marcas = _s.pack(">IH", 16, 1) + _s.pack(">BBHIHI", 0, 1, 0, 27000000, 0xFFFF, 0)
        app = _s.pack(">IBBH", 14, 0, 1, 0) + b"\0" * 10
        cab = b"MPLS0200" + _s.pack(">III", 58, 58 + len(lista), 0) + b"\0" * 20
        pl = bd.ler_mpls(cab + app + lista + marcas, "00001.mpls")
        assert pl.duracao == 270000 and pl.capitulos() == [0], (pl.duracao, pl.capitulos())
        assert [f.idioma for f in pl.faixas()] == ["", "por"]
        return pl.resumo_faixas()

    def janela():
        j = Janela()
        j.show()
        QApplication.processEvents()
        j.close()
        QApplication.sendPostedEvents(None, QEvent.DeferredDelete)
        QApplication.processEvents()

    def ferramentas():
        f = core.achar_ferramentas()
        return core.versao_texto(f) if core.ffmpeg_ok(f) else _t("(FFmpeg não encontrado: normal neste teste)")

    passo("arquivos", arquivos)
    passo("mpls", mpls)
    passo("janela", janela)
    passo("ffmpeg", ferramentas)
    texto = "\n".join(linhas) + "\n" + ("AUTOTESTE OK" if ok[0] else "AUTOTESTE FALHOU") + "\n"
    if destino:
        try:
            Path(destino).write_text(texto, encoding="utf-8")
        except OSError:
            pass
    try:
        if sys.stdout:
            print(texto)
    except Exception:
        pass
    return 0 if ok[0] else 1


def principal():
    app = QApplication(sys.argv)
    app.setApplicationName(NOME_APP)
    app.setApplicationVersion(VERSAO)
    icone = pasta_de_recursos() / "icone.png"
    if icone.is_file():
        app.setWindowIcon(QIcon(str(icone)))
    tema_escuro(app)
    if ERRO_ARQUIVOS:
        texto = (_t("Os arquivos do EternalRemux nesta pasta não combinam ou estão faltando:\n%s\n\nPasta: %s\n\n"
                 "Como resolver: extraia o EternalRemux numa pasta NOVA e vazia. Todos estes precisam ser da "
                 "versão %s: %s.") % (ERRO_ARQUIVOS, os.path.dirname(os.path.abspath(__file__)), VERSAO_ARQUIVOS,
                                     ", ".join(ARQUIVOS)))
        if "--autoteste" in sys.argv:
            print(texto)
            sys.exit(2)
        QMessageBox.critical(None, NOME_APP + _t(" - arquivos de versões diferentes"), texto)
        sys.exit(2)
    if "--autoteste" in sys.argv:
        resto = sys.argv[sys.argv.index("--autoteste") + 1:]
        sys.exit(autoteste(resto[0] if resto and not resto[0].startswith("-") else None))

    def gancho(tipo, valor, tb):
        texto = "".join(traceback.format_exception(tipo, valor, tb))
        try:
            pasta = Path.home() / ".eternalremux"
            pasta.mkdir(exist_ok=True)
            (pasta / "erro.log").write_text(texto, encoding="utf-8")
        except OSError:
            pass
        QMessageBox.critical(None, NOME_APP, _t("Erro inesperado:\n\n") + texto[-1500:])
    sys.excepthook = gancho
    j = Janela()
    tela_cheia_eternaltools(j)
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if args:
        QTimer.singleShot(200, lambda: j.abrir(args[0]))
    sys.exit(app.exec())



def tela_cheia_eternaltools(janela, atalho=True):
    r"""Abre a janela em tela cheia, como todos os apps EternalTools: sem a barra de título e por cima da barra de
    tarefas do Windows. F11 alterna entre tela cheia e janela maximizada; Alt+F4 fecha.
    Para voltar a abrir em janela: %USERPROFILE%\.eternaltools\tela.json com {"tela_cheia": false}."""
    import json as _json
    from pathlib import Path as _Path
    from PySide6.QtCore import Qt as _Qt
    from PySide6.QtGui import QKeySequence as _Seq, QShortcut as _Atalho
    try:
        cfg = _json.loads((_Path.home() / ".eternaltools" / "tela.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cfg = {}
    if atalho:
        def alternar():
            if janela.isFullScreen():
                janela.showMaximized()
            else:
                janela.showFullScreen()
        a = _Atalho(_Seq("F11"), janela)
        a.setContext(_Qt.ShortcutContext.ApplicationShortcut)
        a.activated.connect(alternar)
        janela._atalho_tela_cheia = a
    if isinstance(cfg, dict) and cfg.get("tela_cheia") is False:
        janela.show()
    else:
        janela.showFullScreen()


if __name__ == "__main__":
    principal()
