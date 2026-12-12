from PySide6.QtWidgets import QAbstractSpinBox, QCheckBox  # agregar a tus imports

@staticmethod
def _texto_widget(widget: QWidget | None) -> str:
    """Devuelve el texto visible de un widget incrustado en una celda."""
    if widget is None:
        return ""
    # QSpinBox, QDoubleSpinBox, QDateEdit... (van antes que el fallback,
    # porque internamente contienen un QLineEdit)
    if isinstance(widget, QAbstractSpinBox):
        return widget.text()
    if isinstance(widget, QLineEdit):
        return widget.text().strip()
    if isinstance(widget, QLabel):
        return widget.text()
    if isinstance(widget, QComboBox):
        return widget.currentText()
    if isinstance(widget, QCheckBox):
        return "Sí" if widget.isChecked() else "No"
    # Panel contenedor (como el de producto + descripción)
    partes = [e.text().strip() for e in widget.findChildren(QLineEdit)]
    return " / ".join(p for p in partes if p)

def _valor_celda(self, table: QTableWidget, fila: int, col: int) -> str:
    item = table.item(fila, col)
    if item is not None and item.text():
        return item.text()
    return self._texto_widget(table.cellWidget(fila, col))

def _tabla_a_texto(self, table: QTableWidget, sep: str = " | ",
                   encabezados: bool = True) -> str:
    lineas = []
    if encabezados:
        cabeceras = []
        for col in range(table.columnCount()):
            h = table.horizontalHeaderItem(col)
            cabeceras.append(h.text() if h else "")
        lineas.append(sep.join(cabeceras))
    for fila in range(table.rowCount()):
        lineas.append(sep.join(
            self._valor_celda(table, fila, col)
            for col in range(table.columnCount())
        ))
    return "\n".join(lineas)

def volcar_tabla(self):
    self._reportes += self._tabla_a_texto(self.reporting_table) + "\n"