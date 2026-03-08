from celery import Celery
from celery.signals import task_failure, task_success
import logging

from app.core.config import settings

celery_app = Celery(
    "docuflow",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.worker.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_routes={
        "app.worker.tasks.extract_document_metadata": {"queue": "metadata"},
        "app.worker.tasks.send_email_notification": {"queue": "notifications"},
    },
    beat_schedule={},
)

logger = logging.getLogger(__name__)


@task_failure.connect
def on_task_failure(sender=None, task_id=None, exception=None, **kwargs):
    logger.error(f"Task {sender.name}[{task_id}] failed: {exception}")


@task_success.connect
def on_task_success(sender=None, result=None, **kwargs):
    logger.info(f"Task {sender.name} succeeded")
