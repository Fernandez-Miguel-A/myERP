# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'nuevo_CORREO.ui'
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
from PySide6.QtWidgets import (QAbstractButton, QApplication, QDialog, QDialogButtonBox,
    QGridLayout, QHBoxLayout, QLabel, QLineEdit,
    QSizePolicy, QSpacerItem, QWidget)

from libs.editor_html import EditorHTML

class Ui_Correo(object):
    def setupUi(self, Correo):
        if not Correo.objectName():
            Correo.setObjectName(u"Correo")
        Correo.resize(339, 236)
        self.gridLayout = QGridLayout(Correo)
        self.gridLayout.setObjectName(u"gridLayout")
        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.destino = QLabel(Correo)
        self.destino.setObjectName(u"destino")

        self.horizontalLayout.addWidget(self.destino)

        self.l_edit_dest = QLineEdit(Correo)
        self.l_edit_dest.setObjectName(u"l_edit_dest")

        self.horizontalLayout.addWidget(self.l_edit_dest)


        self.gridLayout.addLayout(self.horizontalLayout, 0, 0, 1, 2)

        self.horizontalLayout_2 = QHBoxLayout()
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.asunto = QLabel(Correo)
        self.asunto.setObjectName(u"asunto")

        self.horizontalLayout_2.addWidget(self.asunto)

        self.l_edit_asunto = QLineEdit(Correo)
        self.l_edit_asunto.setObjectName(u"l_edit_asunto")

        self.horizontalLayout_2.addWidget(self.l_edit_asunto)


        self.gridLayout.addLayout(self.horizontalLayout_2, 1, 0, 1, 2)

        self.msj = QLabel(Correo)
        self.msj.setObjectName(u"msj")

        self.gridLayout.addWidget(self.msj, 2, 0, 1, 1)

        self.t_edit_msj = EditorHTML(Correo)
        self.t_edit_msj.setObjectName(u"t_edit_msj")

        self.gridLayout.addWidget(self.t_edit_msj, 2, 1, 2, 1)

        self.verticalSpacer = QSpacerItem(20, 103, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout.addItem(self.verticalSpacer, 3, 0, 1, 1)

        self.buttonBox = QDialogButtonBox(Correo)
        self.buttonBox.setObjectName(u"buttonBox")
        self.buttonBox.setOrientation(Qt.Orientation.Horizontal)
        self.buttonBox.setStandardButtons(QDialogButtonBox.StandardButton.Cancel|QDialogButtonBox.StandardButton.Ok)

        self.gridLayout.addWidget(self.buttonBox, 4, 0, 1, 2)


        self.retranslateUi(Correo)
        self.buttonBox.accepted.connect(Correo.accept)
        self.buttonBox.rejected.connect(Correo.reject)

        QMetaObject.connectSlotsByName(Correo)
    # setupUi

    def retranslateUi(self, Correo):
        Correo.setWindowTitle(QCoreApplication.translate("Correo", u"Dialog", None))
        self.destino.setText(QCoreApplication.translate("Correo", u"Para:     ", None))
        self.l_edit_dest.setText(QCoreApplication.translate("Correo", u"fernandez.m.alejandro@gmail.com", None))
        self.l_edit_dest.setPlaceholderText(QCoreApplication.translate("Correo", u"nombre@mail.com", None))
        self.asunto.setText(QCoreApplication.translate("Correo", u"Asunto:  ", None))
        self.l_edit_asunto.setText(QCoreApplication.translate("Correo", u"correo informativo", None))
        self.l_edit_asunto.setPlaceholderText(QCoreApplication.translate("Correo", u"Motivo del mensaje.", None))
        self.msj.setText(QCoreApplication.translate("Correo", u"Mensaje:", None))
        self.t_edit_msj.setHtml(QCoreApplication.translate("Correo", u"<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><meta charset=\"utf-8\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"hr { height: 1px; border-width: 0; }\n"
"li.unchecked::marker { content: \"\\2610\"; }\n"
"li.checked::marker { content: \"\\2612\"; }\n"
"</style></head><body style=\" font-family:'Segoe UI'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:12pt; font-weight:700;\">Esto es un mensaje de Prueba.</span></p></body></html>", None))
        self.t_edit_msj.setPlaceholderText(QCoreApplication.translate("Correo", u"Mensaje.", None))
    # retranslateUi

