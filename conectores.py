import smtplib, ssl
from email.message import EmailMessage
from pathlib import Path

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
