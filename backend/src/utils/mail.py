"""Envío de email por SMTP. Sin SMTP_HOST configurado, el mensaje se escribe en el log (útil en desarrollo)."""
import logging
import smtplib
from email.message import EmailMessage

from src.config.env import settings

log = logging.getLogger("keepsy.mail")


def enviar(destino: str, asunto: str, cuerpo: str) -> None:
    if not settings.SMTP_HOST:
        log.warning("SMTP no configurado. Mail para %s — %s\n%s", destino, asunto, cuerpo)
        return
    msg = EmailMessage()
    msg["From"] = settings.SMTP_FROM or settings.SMTP_USER
    msg["To"] = destino
    msg["Subject"] = asunto
    msg.set_content(cuerpo)
    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as s:
            s.starttls()
            if settings.SMTP_USER:
                s.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            s.send_message(msg)
    except Exception:  # nunca debe romper la request: el usuario no se entera de si el mail existe
        log.exception("No se pudo enviar el mail a %s", destino)
