import asyncio
import logging

from app.worker.celery_app import celery_app

logger = logging.getLogger(__name__)


def run_async(coro):
    """Run an async coroutine in a sync Celery task context."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(name="app.worker.tasks.extract_document_metadata", bind=True, max_retries=3)
def extract_document_metadata(self, document_id: int):
    """
    Async task to extract metadata from an uploaded document.
    Runs rule-based extraction and stores results back in the DB.
    """
    logger.info(f"Starting metadata extraction for document {document_id}")

    async def _extract():
        from app.db.session import AsyncSessionLocal
        from app.models.document import Document
        from app.models.audit_log import AuditAction
        from app.services.audit_service import create_audit_log
        from app.utils.metadata_extractor import extract_metadata
        from app.utils.minio_client import minio_client
        from app.core.config import settings
        from sqlalchemy import select

        async with AsyncSessionLocal() as db:
            result = await db.execute(select(Document).where(Document.id == document_id))
            document = result.scalar_one_or_none()

            if not document:
                logger.warning(f"Document {document_id} not found for metadata extraction")
                return

            try:
                # Fetch file from MinIO
                content = minio_client.get_object(document.minio_bucket, document.minio_object_key)

                # Extract metadata
                metadata = extract_metadata(content, document.document_type, document.file_type)

                # Update document
                document.extracted_metadata = metadata
                document.metadata_extracted = True
                document.processing_error = None

                await create_audit_log(
                    db, AuditAction.METADATA_EXTRACTED,
                    f"Metadata extracted for document '{document.title}'",
                    document_id=document.id,
                    metadata={"extraction_method": metadata.get("extraction_method")},
                )
                await db.commit()
                logger.info(f"Metadata extraction completed for document {document_id}")

            except Exception as exc:
                logger.exception(f"Metadata extraction failed for document {document_id}: {exc}")
                document.processing_error = str(exc)
                await create_audit_log(
                    db, AuditAction.METADATA_EXTRACTION_FAILED,
                    f"Metadata extraction failed for document '{document.title}': {exc}",
                    document_id=document.id,
                )
                await db.commit()
                raise

    try:
        run_async(_extract())
    except Exception as exc:
        logger.error(f"Task failed for document {document_id}: {exc}")
        raise self.retry(exc=exc, countdown=60 * (self.request.retries + 1))


@celery_app.task(name="app.worker.tasks.send_email_notification", bind=True, max_retries=3)
def send_email_notification(self, recipient_email: str, subject: str, body: str):
    """
    Stub for email notification sending.
    Integrate with SMTP, SendGrid, SES, etc. in production.
    """
    logger.info(f"[EMAIL STUB] To: {recipient_email} | Subject: {subject}")
    # TODO: Implement actual email sending
    # import smtplib
    # ...
