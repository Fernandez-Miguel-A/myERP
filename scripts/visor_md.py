#!/usr/bin/env python3
"""Visor de Markdown con estilo GitHub (PySide6).

Instalar:  pip install PySide6 "markdown-it-py[linkify]" mdit-py-plugins pygments
Usar:      python visor_md.py [archivo.md]
"""
import html
import re
import sys
from pathlib import Path

from markdown_it import MarkdownIt
from mdit_py_plugins.tasklists import tasklists_plugin
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import TextLexer, get_lexer_by_name
from pygments.util import ClassNotFound
from PySide6.QtCore import QFileSystemWatcher, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QImage, QKeySequence, QShortcut
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest
from PySide6.QtWidgets import (QApplication, QFileDialog, QHBoxLayout, QLineEdit,
                               QMainWindow, QPushButton, QTextBrowser,
                               QVBoxLayout, QWidget)

EXTENSIONES = {".md", ".markdown", ".mdown", ".mkd"}
# Lenguajes cuyos bloques de código llevan botón "Copiar"
CON_BOTON = {"powershell", "pwsh", "ps1", "ps"}

CSS = """
body { font-family: 'Segoe UI', 'Helvetica Neue', 'Noto Sans', Arial; font-size: 15px; color: #1f2328; }
h1 { font-size: 30px; font-weight: 700; margin-top: 24px; margin-bottom: 8px; }
h2 { font-size: 23px; font-weight: 700; margin-top: 24px; margin-bottom: 8px; }
h3 { font-size: 19px; font-weight: 700; margin-top: 20px; }
h4, h5, h6 { font-size: 15px; font-weight: 700; margin-top: 18px; }
p, ul, ol { margin-bottom: 14px; line-height: 150%; }
li { margin-bottom: 4px; }
a { color: #0969da; text-decoration: none; }
code { font-family: Consolas, Menlo, 'DejaVu Sans Mono', monospace; font-size: 13px; background-color: #eff1f3; }
pre { font-family: Consolas, Menlo, 'DejaVu Sans Mono', monospace; font-size: 13px; white-space: pre-wrap; margin: 0; line-height: 140%; }
th { background-color: #e6eaef; font-weight: 700; }
"""


def slug(texto, usados):
    """Genera anclas como las de GitHub (para índices [ir](#seccion))."""
    base = re.sub(r"[^\w\- ]", "", texto.strip().lower()).replace(" ", "-")
    nombre, n = base, 1
    while nombre in usados:
        nombre, n = f"{base}-{n}", n + 1
    usados.add(nombre)
    return nombre


def bloque_codigo(codigo, lenguaje, bloques):
    try:
        lexer = get_lexer_by_name(lenguaje) if lenguaje else TextLexer()
    except ClassNotFound:
        lexer = TextLexer()
    coloreado = highlight(codigo, lexer, HtmlFormatter(nowrap=True, noclasses=True))
    boton = ""
    if lenguaje.lower() in CON_BOTON:
        # QTextBrowser no admite botones HTML: se usa un enlace "copiar:N".
        # Sin el salto final, al pegar no se ejecuta sola la última línea.
        boton = ('<tr><td bgcolor="#d1d9e0" align="right" style="padding:6px">'
                 f'<a href="copiar:{len(bloques)}">📋 Copiar</a></td></tr>')
        bloques.append(codigo.rstrip("\n"))
    return ('<table width="100%" cellpadding="14" cellspacing="0" style="margin-bottom:16px">'
            f'{boton}<tr><td bgcolor="#e6eaef"><pre>{coloreado.rstrip()}</pre></td></tr></table>')


def crear_parser():
    md = MarkdownIt("gfm-like", {"html": True}).use(tasklists_plugin)

    def fence(tokens, i, options, env):
        info = tokens[i].info.split()
        return bloque_codigo(tokens[i].content, info[0] if info else "", env["bloques"])

    md.renderer.rules.update({
        "fence": fence,
        "code_block": fence,
        # Qt no soporta bordes CSS en bloques: se imitan con tablas y líneas
        "blockquote_open": lambda *a: (
            '<table cellpadding="0" cellspacing="0" style="margin-bottom:14px">'
            '<tr><td width="4" bgcolor="#d1d9e0"></td>'
            '<td style="padding-left:14px; color:#59636e">'),
        "blockquote_close": lambda *a: "</td></tr></table>",
        "table_open": lambda *a: (
            '<table border="1" cellpadding="7" cellspacing="0" '
            'style="border-collapse:collapse; border-color:#d1d9e0; margin-bottom:16px">'),
        "heading_close": lambda tokens, i, *a: (
            f"</{tokens[i].tag}>" + ("<hr>" if tokens[i].tag in ("h1", "h2") else "")),
    })
    return md


def markdown_a_html(md, texto):
    env, usados = {"bloques": []}, set()
    tokens = md.parse(texto, env)
    for i, token in enumerate(tokens):
        if token.type == "heading_open":
            inline = tokens[i + 1]
            plano = "".join(h.content for h in inline.children
                            if h.type in ("text", "code_inline"))
            ancla = type(inline)("html_inline", "", 0)
            ancla.content = f'<a name="{html.escape(slug(plano, usados))}"></a>'
            inline.children.insert(0, ancla)
    salida = md.renderer.render(tokens, md.options, env)
    # Casillas de las listas de tareas
    salida = re.sub(r"<input[^>]*task-list-item-checkbox[^>]*>",
                    lambda m: "☑" if "checked=" in m.group(0) else "☐", salida)
    return salida, env["bloques"]


class VisorMarkdown(QTextBrowser):
    archivo_soltado = Signal(str)

    def __init__(self):
        super().__init__()
        self.md = crear_parser()
        self.ruta = None
        self.imagenes = {}
        self.bloques = []
        self.red = QNetworkAccessManager(self)
        self.redibujar = QTimer(self, singleShot=True, interval=200)
        self.redibujar.timeout.connect(self.mostrar)

        self.setOpenLinks(False)
        self.setAcceptDrops(True)
        self.document().setDefaultStyleSheet(CSS)
        self.document().setDocumentMargin(32)
        self.setStyleSheet("QTextBrowser { background: white; color: #1f2328; border: none; }")
        self.setPlaceholderText("Arrastrá un archivo .md aquí o escribí su ruta arriba.")

    def cargar(self, ruta):
        texto = ruta.read_text(encoding="utf-8-sig", errors="replace")
        mismo = ruta == self.ruta
        posicion = self.verticalScrollBar().value()
        self.ruta = ruta
        self.cuerpo, self.bloques = markdown_a_html(self.md, texto)
        self.setHtml(self.cuerpo)
        self.verticalScrollBar().setValue(posicion if mismo else 0)

    def mostrar(self):
        """Vuelve a dibujar cuando llega una imagen remota."""
        if self.ruta:
            posicion = self.verticalScrollBar().value()
            self.setHtml(self.cuerpo)
            self.verticalScrollBar().setValue(posicion)

    # --- Imágenes locales y remotas ---
    def loadResource(self, tipo, url):
        clave = url.toString()
        if clave not in self.imagenes:
            self.imagenes[clave] = QImage()
            if url.scheme() in ("http", "https"):
                peticion = QNetworkRequest(url)
                respuesta = self.red.get(peticion)
                respuesta.finished.connect(lambda r=respuesta, c=clave: self._descargada(r, c))
            elif self.ruta:
                local = url.toLocalFile() if url.isLocalFile() else url.path()
                self.imagenes[clave] = QImage(str(self.ruta.parent / local))
        imagen = self.imagenes[clave]
        ancho = max(self.viewport().width() - 80, 100)
        if imagen.width() > ancho:
            return imagen.scaledToWidth(ancho, Qt.SmoothTransformation)
        return imagen

    def _descargada(self, respuesta, clave):
        imagen = QImage()
        if imagen.loadFromData(respuesta.readAll()):
            self.imagenes[clave] = imagen
            self.redibujar.start()
        respuesta.deleteLater()

    # --- Arrastrar y soltar ---
    def dragEnterEvent(self, evento):
        if any(Path(u.toLocalFile()).suffix.lower() in EXTENSIONES
               for u in evento.mimeData().urls()):
            evento.acceptProposedAction()

    def dragMoveEvent(self, evento):
        evento.acceptProposedAction()

    def dropEvent(self, evento):
        for url in evento.mimeData().urls():
            if Path(url.toLocalFile()).suffix.lower() in EXTENSIONES:
                evento.acceptProposedAction()
                self.archivo_soltado.emit(url.toLocalFile())
                return


class Ventana(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Visor Markdown")
        self.resize(1000, 750)

        self.campo = QLineEdit(placeholderText="Ruta del archivo .md")
        self.campo.returnPressed.connect(lambda: self.abrir(self.campo.text()))
        boton_abrir = QPushButton("Abrir")
        boton_abrir.clicked.connect(lambda: self.abrir(self.campo.text()))
        boton_examinar = QPushButton("Examinar…")
        boton_examinar.clicked.connect(self.examinar)

        self.visor = VisorMarkdown()
        self.visor.archivo_soltado.connect(self.abrir)
        self.visor.anchorClicked.connect(self.seguir_enlace)

        barra = QHBoxLayout()
        for widget in (self.campo, boton_abrir, boton_examinar):
            barra.addWidget(widget)
        central = QWidget()
        caja = QVBoxLayout(central)
        caja.addLayout(barra)
        caja.addWidget(self.visor)
        self.setCentralWidget(central)

        # Recarga automática al guardar el archivo en otro editor
        self.vigilante = QFileSystemWatcher(self)
        self.vigilante.fileChanged.connect(
            lambda ruta: QTimer.singleShot(200, lambda: self.recargar(ruta)))

        QShortcut(QKeySequence.Open, self, self.examinar)
        QShortcut(QKeySequence("F5"), self, lambda: self.recargar(str(self.visor.ruta)))

    def abrir(self, texto):
        texto = texto.strip().strip("\"'")
        if not texto:
            return
        if texto.startswith("file:"):
            texto = QUrl(texto).toLocalFile()
        ruta = Path(texto).expanduser().resolve()
        if not ruta.is_file() or ruta.suffix.lower() not in EXTENSIONES:
            self.statusBar().showMessage(f"No es un archivo Markdown válido: {ruta}", 5000)
            return
        try:
            self.visor.cargar(ruta)
        except OSError as error:
            self.statusBar().showMessage(f"No se pudo leer: {error}", 5000)
            return
        if self.vigilante.files():
            self.vigilante.removePaths(self.vigilante.files())
        self.vigilante.addPath(str(ruta))
        self.campo.setText(str(ruta))
        self.setWindowTitle(f"{ruta.name} - Visor Markdown")
        self.statusBar().showMessage("Archivo cargado", 2000)

    def recargar(self, ruta):
        if self.visor.ruta and ruta == str(self.visor.ruta):
            self.abrir(ruta)

    def examinar(self):
        ruta, _ = QFileDialog.getOpenFileName(
            self, "Abrir Markdown", "", "Markdown (*.md *.markdown *.mdown *.mkd)")
        if ruta:
            self.abrir(ruta)

    def seguir_enlace(self, url):
        if url.scheme() == "copiar":
            QApplication.clipboard().setText(self.visor.bloques[int(url.path())])
            self.statusBar().showMessage("Código copiado al portapapeles", 2000)
        elif url.scheme() in ("http", "https", "mailto"):
            QDesktopServices.openUrl(url)
        elif not url.path() and url.fragment():
            self.visor.scrollToAnchor(url.fragment())
        elif self.visor.ruta:
            destino = (self.visor.ruta.parent / url.path()).resolve()
            if destino.suffix.lower() in EXTENSIONES:
                self.abrir(str(destino))
                if url.fragment():
                    self.visor.scrollToAnchor(url.fragment())


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = Ventana()
    ventana.show()
    if len(sys.argv) > 1:
        ventana.abrir(sys.argv[1])
    sys.exit(app.exec())