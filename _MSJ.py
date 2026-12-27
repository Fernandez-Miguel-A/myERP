
import sys, os

from PySide6.QtWidgets import QApplication, QDialog, QGraphicsDropShadowEffect
from PySide6.QtGui import QPixmap, QColor
from PySide6.QtCore import Qt, QTimer

from ui_files._msj_flota_v3_ui import Ui_Msj_flotante

BASE = os.path.dirname(os.path.abspath(__file__))
imagenes = os.path.join(BASE, "imagenes")

class Informacion_msj(QDialog):
    """docstring for Informacion_msj"""
    def __init__(self, parent=None, msj="Factura Eliminada", icon=0):
        super(Informacion_msj, self).__init__(parent)
        self.ui = Ui_Msj_flotante()
        self.ui.setupUi(self)
        self._nombre_image = ["check_verde.png", "check_red.png", "check_blue.png"]

        self.ui.l_msj.setText(msj)
        self.ui.icono.setPixmap(QPixmap(os.path.join(imagenes, self._nombre_image[icon])))
        self.ui.btn_exit.setCursor(Qt.PointingHandCursor)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Popup)# Qt.Dialog | 
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.resize(360, 76)

        # La sombra no se puede hacer con QSS
        sombra = QGraphicsDropShadowEffect(self.ui.card)
        sombra.setBlurRadius(16)
        sombra.setOffset(0, 2)
        sombra.setColor(QColor(0, 0, 0, 45))
        self.ui.card.setGraphicsEffect(sombra)

    def showEvent(self, event):
        super().showEvent(event)
        QTimer.singleShot(3500, self.accept)  # 3500 ms = 3.5 s

    def setText(self, texto: str):
        self.ui.l_msj.setText(texto)

    def setPos_v0(self, x, y) -> None:
        self.move(x-self.width(), y)

    def setPos(self, p) -> None:
        self.move(p.x() - self.width() + 1, p.y())

        


def main() -> int:
    app = QApplication(sys.argv)
    d = Informacion_msj()
    d.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
