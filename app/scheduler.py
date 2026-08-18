"""Wiring do job diário de lembretes no APScheduler."""
from __future__ import annotations

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config import get_settings
from app.database import SessionLocal
from app.services.notifications import EmailNotificationChannel
from app.services.reminders import executar_lembretes_diarios

_scheduler: BackgroundScheduler | None = None


def rodar_job_lembretes() -> dict[str, object]:
    db = SessionLocal()
    try:
        return executar_lembretes_diarios(db, EmailNotificationChannel())
    finally:
        db.close()


def iniciar_scheduler() -> BackgroundScheduler:
    global _scheduler
    if _scheduler is not None:
        return _scheduler

    settings = get_settings()
    _scheduler = BackgroundScheduler()
    _scheduler.add_job(
        rodar_job_lembretes,
        CronTrigger(hour=settings.scheduler_hour, minute=settings.scheduler_minute),
        id="lembretes_diarios",
        replace_existing=True,
    )
    _scheduler.start()
    return _scheduler


def parar_scheduler() -> None:
    global _scheduler
    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None
