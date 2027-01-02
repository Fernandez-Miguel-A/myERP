import smtplib, ssl
from email.message import EmailMessage
from pathlib import Path

from _MSJ import Informacion_msj

def enviar_correo(host, puerto, usuario, clave, destinatario, asunto, cuerpo, adjunto=None):
    msg = EmailMessage()
    msg["From"] = usuario
    msg["To"] = destinatario
    msg["Subject"] = asunto
    ##msg.set_content(cuerpo)
    msg.add_alternative(cuerpo, subtype="html")  # versión HTML
    if adjunto:
        p = Path(adjunto)
        msg.add_attachment(p.read_bytes(), maintype="application",
                           subtype="octet-stream", filename=p.name)
    with smtplib.SMTP(host, puerto, timeout=30) as s:
        s.starttls(context=ssl.create_default_context())
        s.login(usuario, clave)
        s.send_message(msg)



from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal
from PySide6.QtWidgets import QDialog, QMessageBox

from ui_files.nuevo_CORREO import Ui_Correo


class Senales(QObject):
    ok = Signal()
    error = Signal(str)

class EnvioTask(QRunnable):
    def __init__(self, **datos):
        super().__init__()
        self.datos = datos
        self.senales = Senales()
        self.setAutoDelete(False)  # evita que se destruya antes de emitir las señales

    def run(self):
        try:
            enviar_correo(**self.datos)
            self.senales.ok.emit()
        except smtplib.SMTPAuthenticationError:
            self.senales.error.emit("Gmail rechazó las credenciales. Revisá que uses una "
                                    "contraseña de aplicación y la dirección completa.")
        except Exception as e:
            self.senales.error.emit(str(e))




class _Correo(QDialog):
    """docstring for _Correo"""
    def __init__(self, parent=None, wid_border=None):
        super(_Correo, self).__init__(parent)
        self.ui = Ui_Correo()
        self.ui.setupUi(self)
        self.wid_border = wid_border
        self._task = None
        self._clave_app = None

        self.accepted.connect(lambda: self.crear_msg(self.ui.l_edit_dest.text(),
            self.ui.l_edit_asunto.text(), self.ui.t_edit_msj.toHtml())
        )
        self.msj_ok = Informacion_msj(None, "Correo enviado", 0)
        self.msj_error = Informacion_msj(None, "", 1)

    def setDestinatario(self, txt:str) -> None:
        self.ui.l_edit_dest.setText(txt)

    def setAsunto(self, txt:str) -> None:
        self.ui.l_edit_asunto.setText(txt)

    def moveCursor(self, cur) -> None:
        self.ui.t_edit_msj.moveCursor(cur)

    def insertPlainText(self, texto: str) -> None:
        self.ui.t_edit_msj.insertPlainText(texto)

    def insertHtml(self, texto:str) -> None:
        self.ui.t_edit_msj.insertHtml(texto)

    def set_text(self, s:str) -> None:
        self.ui.t_edit_msj.setPlainText(s)

    def setClave_de_app(self, clave:str) -> None:
        self._clave_app = clave

    def getClave_de_app(self) -> str:
        return self._clave_app


    def crear_msg(self, dest, asunto, cuerpo):
        self._task = EnvioTask(host="smtp.gmail.com", puerto=587, usuario="myerp.myapp.2026@gmail.com", clave=self._clave_app,
                               destinatario=dest, asunto=asunto, cuerpo=cuerpo)
        self._task.senales.ok.connect(lambda: (self.msj_ok.setPos(self.wid_border.mapToGlobal(self.wid_border.rect().topRight())), 
            self.msj_ok.show())
        )
        self._task.senales.error.connect(lambda m: (self.msj_error.setPos(self.wid_border.mapToGlobal(self.wid_border.rect().topRight())), 
            self.msj_error.setText(m), self.msj_error.show())
        )
