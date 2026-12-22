# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file '_msj_flota_v2_ui.ui'
##
## Created by: Qt User Interface Compiler version 6.11.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QDialog, QFrame, QLabel,
    QPushButton, QSizePolicy, QWidget)

class Ui_Msj_flotante(object):
    def setupUi(self, Msj_flotante):
        if not Msj_flotante.objectName():
            Msj_flotante.setObjectName(u"Msj_flotante")
        Msj_flotante.resize(344, 76)
        self.card = QFrame(Msj_flotante)
        self.card.setObjectName(u"card")
        self.card.setGeometry(QRect(8, 8, 328, 60))
        self.icono = QLabel(self.card)
        self.icono.setObjectName(u"icono")
        self.icono.setGeometry(QRect(18, 19, 22, 22))
        self.icono.setPixmap(QPixmap(u"check_verde.png"))
        self.icono.setScaledContents(True)
        self.l_msj = QLabel(self.card)
        self.l_msj.setObjectName(u"l_msj")
        self.l_msj.setGeometry(QRect(52, 10, 224, 40))
        self.btn_exit = QPushButton(self.card)
        self.btn_exit.setObjectName(u"btn_exit")
        self.btn_exit.setGeometry(QRect(286, 14, 31, 31))
        self.btn_exit.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        self.retranslateUi(Msj_flotante)
        self.btn_exit.clicked["bool"].connect(Msj_flotante.accept)

        QMetaObject.connectSlotsByName(Msj_flotante)
    # setupUi

    def retranslateUi(self, Msj_flotante):
        Msj_flotante.setWindowTitle(QCoreApplication.translate("Msj_flotante", u"Dialog", None))
        Msj_flotante.setStyleSheet(QCoreApplication.translate("Msj_flotante", u"QDialog {\n"
"    background: transparent;\n"
"}\n"
"\n"
"QFrame#card {\n"
"    background-color: #ffffff;\n"
"    border: 1px solid #e3e3e3;\n"
"    border-radius: 16px;\n"
"}\n"
"\n"
"QLabel#l_msj {\n"
"    background: transparent;\n"
"    color: #0d0d0d;\n"
"    font-family: \"Segoe UI\", \"Helvetica Neue\", Arial;\n"
"    font-size: 15px;\n"
"    font-weight: 600;\n"
"}\n"
"\n"
"QLabel#l_msj {\n"
"    background: transparent;\n"
"}\n"
"\n"
"QPushButton#btn_exit {\n"
"    background-color: transparent;\n"
"    border: none;\n"
"    border-radius: 8px;\n"
"    color: #4a4a4a;\n"
"    font-family: \"Segoe UI\", Arial;\n"
"    font-size: 22px;\n"
"    font-weight: 300;\n"
"    padding: 0px 0px 3px 0px;\n"
"}\n"
"\n"
"QPushButton#btn_exit:hover {\n"
"    background-color: #f0f0f0;\n"
"    color: #0d0d0d;\n"
"}\n"
"\n"
"QPushButton#btn_exit:pressed {\n"
"    background-color: #e4e4e4;\n"
"}\n"
"", None))
        self.icono.setText("")
        self.l_msj.setText(QCoreApplication.translate("Msj_flotante", u"Factura eliminada", None))
        self.btn_exit.setText(QCoreApplication.translate("Msj_flotante", u"\u00d7", None))
    # retranslateUi

