# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'msj_elim.ui'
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
from PySide6.QtWidgets import (QApplication, QDialog, QLabel, QPushButton,
    QSizePolicy, QWidget)

class Ui_Msj_flotante(object):
    def setupUi(self, Msj_flotante):
        if not Msj_flotante.objectName():
            Msj_flotante.setObjectName(u"Msj_flotante")
        Msj_flotante.resize(344, 76)
        self.btn_exit = QPushButton(Msj_flotante)
        self.btn_exit.setObjectName(u"btn_exit")
        self.btn_exit.setGeometry(QRect(300, 20, 31, 31))
        self.l_msj = QLabel(Msj_flotante)
        self.l_msj.setObjectName(u"l_msj")
        self.l_msj.setGeometry(QRect(20, 10, 251, 51))

        self.retranslateUi(Msj_flotante)
        self.btn_exit.clicked["bool"].connect(Msj_flotante.accept)

        QMetaObject.connectSlotsByName(Msj_flotante)
    # setupUi

    def retranslateUi(self, Msj_flotante):
        Msj_flotante.setWindowTitle(QCoreApplication.translate("Msj_flotante", u"Dialog", None))
        self.btn_exit.setText(QCoreApplication.translate("Msj_flotante", u"X", None))
        self.l_msj.setText(QCoreApplication.translate("Msj_flotante", u"Factura Eliminada:", None))
    # retranslateUi

