"""Canal de notificação abstrato. Hoje só existe e-mail, mas a interface
existe pra permitir adicionar outros canais (WhatsApp, SMS, push) depois sem
tocar em app/services/reminders.py.
"""
from __future__ import annotations

import smtplib
from abc import ABC, abstractmethod
from email.message import EmailMessage

from app.config import Settings, get_settings


class NotificationChannel(ABC):
    @abstractmethod
    def enviar(self, destinatario: str, assunto: str, corpo: str) -> None:
        """Envia uma mensagem. Implementações devem levantar exceção em caso
        de falha — quem chama decide se registra o lembrete como enviado."""


class EmailNotificationChannel(NotificationChannel):
    def __init__(self, settings: Settings | None = None):
        self._settings = settings or get_settings()

    def enviar(self, destinatario: str, assunto: str, corpo: str) -> None:
        settings = self._settings
        mensagem = EmailMessage()
        mensagem["Subject"] = assunto
        mensagem["From"] = settings.smtp_from
        mensagem["To"] = destinatario
        mensagem.set_content(corpo)

        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as smtp:
            if settings.smtp_use_tls:
                smtp.starttls()
            if settings.smtp_user:
                smtp.login(settings.smtp_user, settings.smtp_password)
            smtp.send_message(mensagem)


class InMemoryNotificationChannel(NotificationChannel):
    """Canal usado em testes: só acumula as mensagens enviadas."""

    def __init__(self):
        self.enviadas: list[dict[str, str]] = []

    def enviar(self, destinatario: str, assunto: str, corpo: str) -> None:
        self.enviadas.append({"destinatario": destinatario, "assunto": assunto, "corpo": corpo})
