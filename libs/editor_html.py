"""Editor HTML visual (WYSIWYG) sobre QTextEdit, reutilizable. Requiere PySide6."""
import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import (QAction, QActionGroup, QColor, QFont, QKeySequence,
                           QPalette, QTextBlockFormat, QTextCharFormat,
                           QTextCursor, QTextListFormat)
from PySide6.QtWidgets import (QApplication, QColorDialog, QComboBox, QFileDialog,
                               QFontComboBox, QMainWindow, QMessageBox,
                               QPlainTextEdit, QStackedWidget, QTextEdit,
                               QToolBar, QVBoxLayout, QWidget)

NORMAL, NEGRITA = 400, 700
TAMANO_BASE = 12


class EditorHTML(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.editor = QTextEdit()
        self.editor.setObjectName("MAILs")
        base = QFont(self.editor.font())
        base.setPointSize(TAMANO_BASE)
        self.editor.document().setDefaultFont(base)
        self.codigo = QPlainTextEdit()  # vista del código HTML
        self.pila = QStackedWidget()
        self.pila.addWidget(self.editor)
        self.pila.addWidget(self.codigo)

        self.barra_archivo = QToolBar()
        self.barra_formato = QToolBar()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.barra_archivo)
        layout.addWidget(self.barra_formato)
        layout.addWidget(self.pila)

        self._crear_barra_archivo()
        self._crear_barra_formato()
        self.editor.currentCharFormatChanged.connect(self._sync_formato)
        self.editor.cursorPositionChanged.connect(self._sync_parrafo)
        self._sync_formato(self.editor.currentCharFormat())
        self._sync_parrafo()

    # ---------- API pública ----------
    def toHtml(self) -> str:
        self._aplicar_codigo()
        return self.editor.toHtml()

    def setHtml(self, texto: str) -> None:
        self.ver_codigo.setChecked(False)
        self.editor.setHtml(texto)

    def setPlaceholderText(self, texto:str) -> None:
        self.editor.setPlaceholderText(texto)

    def setPlainText(self, texto:str) -> None:
        self.editor.setPlainText(texto)

    def moveCursor(self, cur) -> None:
        self.editor.moveCursor(cur)

    def insertPlainText(self, texto: str) -> None:
        self.editor.insertPlainText(texto)

    def insertHtml(self, texto: str) -> None: ### Pendiente de testeo.
        self.editor.insertHtml(texto)


    # ---------- Barras ----------
    def _accion(self, barra, texto, ayuda, funcion, atajo=None, marcable=False):
        accion = QAction(texto, self)
        accion.setToolTip(ayuda)
        accion.setCheckable(marcable)
        if atajo:
            accion.setShortcut(QKeySequence(atajo))
            accion.setShortcutContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
            self.addAction(accion)
        accion.triggered.connect(funcion)
        barra.addAction(accion)
        return accion

    def _crear_barra_archivo(self):
        b = self.barra_archivo
        self._accion(b, "Abrir", "Abrir archivo HTML", self.abrir, "Ctrl+O")
        self._accion(b, "Guardar", "Guardar como HTML", self.guardar, "Ctrl+S")
        b.addSeparator()
        self._accion(b, "Deshacer", "Deshacer (Ctrl+Z)", self.editor.undo)
        self._accion(b, "Rehacer", "Rehacer", self.editor.redo)
        b.addSeparator()
        self.ver_codigo = self._accion(b, "<> HTML", "Ver o editar el código",
                                       lambda _: None, marcable=True)
        self.ver_codigo.toggled.connect(self._cambiar_vista)

    def _crear_barra_formato(self):
        b = self.barra_formato

        self.estilo = QComboBox()
        self.estilo.addItems(["Normal", "Título 1", "Título 2", "Título 3"])
        self.estilo.activated.connect(self._titulo)
        b.addWidget(self.estilo)
        b.addSeparator()

        self.fuente = QFontComboBox()
        self.fuente.textActivated.connect(self._familia)
        b.addWidget(self.fuente)
        b.addSeparator()

        self.tamano = QComboBox()
        self.tamano.setEditable(True)
        self.tamano.addItems("8 9 10 11 12 14 16 18 20 24 28 32 36 48 72".split())
        self.tamano.textActivated.connect(self._tamano)
        b.addWidget(self.tamano)
        b.addSeparator()

        self.negrita = self._accion(b, "N", "Negrita (Ctrl+B)", self._negrita, "Ctrl+B", True)
        self.cursiva = self._accion(b, "K", "Cursiva (Ctrl+I)", self._cursiva, "Ctrl+I", True)
        self.subrayado = self._accion(b, "S", "Subrayado (Ctrl+U)", self._subrayado, "Ctrl+U", True)
        self.tachado = self._accion(b, "ab", "Tachado", self._tachado, marcable=True)
        for accion, metodo in ((self.negrita, "setBold"), (self.cursiva, "setItalic"),
                               (self.subrayado, "setUnderline"), (self.tachado, "setStrikeOut")):
            letra = QFont(self.font())
            getattr(letra, metodo)(True)
            accion.setFont(letra)

        self._accion(b, "Color", "Color del texto", lambda: self._color(False))
        self._accion(b, "Resaltar", "Color de fondo", lambda: self._color(True))
        self._accion(b, "Limpiar", "Quitar formato de la selección",
                     lambda: self.editor.setCurrentCharFormat(QTextCharFormat()))
        b.addSeparator()

        grupo = QActionGroup(self)
        self.alineaciones = []
        A = Qt.AlignmentFlag
        for texto, ayuda, valor in (("Izq", "Alinear a la izquierda", A.AlignLeft),
                                    ("Centro", "Centrar", A.AlignHCenter),
                                    ("Der", "Alinear a la derecha", A.AlignRight),
                                    ("Just", "Justificar", A.AlignJustify)):
            accion = self._accion(b, texto, ayuda,
                                  lambda _, v=valor: self._alinear(v), marcable=True)
            grupo.addAction(accion)
            self.alineaciones.append((valor, accion))
        b.addSeparator()

        S = QTextListFormat.Style
        self._accion(b, "• Lista", "Lista con viñetas", lambda: self._lista(S.ListDisc))
        self._accion(b, "1. Lista", "Lista numerada", lambda: self._lista(S.ListDecimal))

    # ---------- Formato ----------
    def _aplicar(self, formato):
        """Aplica a la selección, o al texto que se escriba a continuación."""
        self.editor.mergeCurrentCharFormat(formato)
        self.editor.setFocus()

    def _familia(self, nombre):
        f = QTextCharFormat()
        f.setFontFamilies([nombre])
        self._aplicar(f)

    def _tamano(self, texto):
        try:
            puntos = float(texto.replace(",", "."))
        except ValueError:
            return
        if 1 <= puntos <= 400:
            f = QTextCharFormat()
            f.setFontPointSize(puntos)
            self._aplicar(f)

    def _negrita(self, activo):
        f = QTextCharFormat()
        f.setFontWeight(NEGRITA if activo else NORMAL)
        self._aplicar(f)

    def _cursiva(self, activo):
        f = QTextCharFormat()
        f.setFontItalic(activo)
        self._aplicar(f)

    def _subrayado(self, activo):
        f = QTextCharFormat()
        f.setFontUnderline(activo)
        self._aplicar(f)

    def _tachado(self, activo):
        f = QTextCharFormat()
        f.setFontStrikeOut(activo)
        self._aplicar(f)

    def _color_actual(self, fondo) -> QColor:
        """Color del comienzo de la selección, o del texto donde está el cursor."""
        cursor = self.editor.textCursor()
        if cursor.hasSelection():
            # charFormat() devuelve el formato del carácter ANTERIOR al cursor
            cursor.setPosition(cursor.selectionStart() + 1)
        formato = cursor.charFormat() if self.editor.textCursor().hasSelection() \
            else self.editor.currentCharFormat()
        pincel = formato.background() if fondo else formato.foreground()
        if pincel.style() == Qt.BrushStyle.NoBrush:  # sin color asignado
            rol = QPalette.ColorRole.Base if fondo else QPalette.ColorRole.Text
            return self.editor.palette().color(rol)
        return pincel.color()

    def _color(self, fondo):
        color = QColorDialog.getColor(self._color_actual(fondo), self)
        if not color.isValid():
            return
        f = QTextCharFormat()
        if fondo:
            f.setBackground(color)
        else:
            f.setForeground(color)
        self._aplicar(f)

    def _titulo(self, nivel):
        cursor = self.editor.textCursor()
        inicio, fin = cursor.selectionStart(), cursor.selectionEnd()
        cursor.beginEditBlock()
        cursor.setPosition(inicio)
        cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock)
        cursor.setPosition(fin, QTextCursor.MoveMode.KeepAnchor)
        cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock,
                            QTextCursor.MoveMode.KeepAnchor)
        bloque = QTextBlockFormat()
        bloque.setHeadingLevel(nivel)
        cursor.mergeBlockFormat(bloque)
        f = QTextCharFormat()
        f.setFontPointSize((TAMANO_BASE, 24, 18, 14)[nivel])
        f.setFontWeight(NEGRITA if nivel else NORMAL)
        cursor.mergeCharFormat(f)
        cursor.endEditBlock()
        self._aplicar(f)

    def _alinear(self, valor):
        self.editor.setAlignment(valor | Qt.AlignmentFlag.AlignAbsolute)
        self.editor.setFocus()

    def _lista(self, estilo):
        cursor = self.editor.textCursor()
        actual = cursor.currentList()
        cursor.beginEditBlock()
        if actual and actual.format().style() == estilo:  # quitar la lista
            bloque = cursor.blockFormat()
            bloque.setObjectIndex(-1)
            bloque.setIndent(0)
            cursor.setBlockFormat(bloque)
        else:
            cursor.createList(estilo)
        cursor.endEditBlock()

    # ---------- Sincronizar botones con el cursor ----------
    def _sync_formato(self, formato):
        letra = self.editor.currentFont()
        self.fuente.setCurrentFont(letra)
        puntos = formato.fontPointSize() or TAMANO_BASE
        self.tamano.setCurrentText(f"{puntos:g}")
        self.negrita.setChecked(letra.bold())
        self.cursiva.setChecked(letra.italic())
        self.subrayado.setChecked(letra.underline())
        self.tachado.setChecked(letra.strikeOut())

    def _sync_parrafo(self):
        for valor, accion in self.alineaciones:
            if self.editor.alignment() & valor:
                accion.setChecked(True)
        nivel = self.editor.textCursor().blockFormat().headingLevel()
        self.estilo.setCurrentIndex(nivel if nivel <= 3 else 0)

    # ---------- Código HTML y archivos ----------
    def _aplicar_codigo(self):
        if self.ver_codigo.isChecked() and self.codigo.document().isModified():
            self.editor.setHtml(self.codigo.toPlainText())
            self.codigo.document().setModified(False)

    def _cambiar_vista(self, mostrar_codigo):
        if mostrar_codigo:
            self.codigo.setPlainText(self.editor.toHtml())
            self.codigo.document().setModified(False)
        elif self.codigo.document().isModified():
            self.editor.setHtml(self.codigo.toPlainText())
        self.pila.setCurrentIndex(int(mostrar_codigo))
        self.barra_formato.setEnabled(not mostrar_codigo)
        for accion in self.actions():  # atajos de formato
            if accion.text() in ("N", "K", "S"):
                accion.setEnabled(not mostrar_codigo)

    def abrir(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Abrir", "", "HTML (*.html *.htm)")
        if not ruta:
            return
        try:
            self.setHtml(Path(ruta).read_text(encoding="utf-8"))
        except (OSError, UnicodeError) as error:
            QMessageBox.warning(self, "No se pudo abrir", str(error))

    def guardar(self):
        ruta, _ = QFileDialog.getSaveFileName(self, "Guardar", "documento.html",
                                              "HTML (*.html *.htm)")
        if not ruta:
            return
        try:
            Path(ruta).write_text(self.toHtml(), encoding="utf-8")
        except OSError as error:
            QMessageBox.warning(self, "No se pudo guardar", str(error))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = QMainWindow()
    ventana.setWindowTitle("Editor HTML")
    editor = EditorHTML()
    editor.setHtml("<h2>Hola</h2><p>Escribí <b>acá</b> tu <i>texto</i>.</p>")
    ventana.setCentralWidget(editor)
    ventana.resize(1000, 650)
    ventana.show()
    sys.exit(app.exec())
