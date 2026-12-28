from __future__ import annotations

import sys, ctypes
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication


from database import InvoiceDatabase
from main_window import MainWindow




def main() -> int:
    app = QApplication(sys.argv)

    # Identificador propio para que Windows agrupe bien la app en la barra
    if sys.platform == "win32":
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("miempresa.miapp.1")
        
    app.setWindowIcon(QIcon(str(Path(__file__).parent / "imagenes" / "ghidra.ico")))
    app.setApplicationName("myERP")
    app.setOrganizationName("App")
    window = MainWindow(InvoiceDatabase())
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
