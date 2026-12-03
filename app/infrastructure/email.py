"""Plain-text email over SMTP.

If ``SMTP_HOST`` is not set (local development), the message is logged instead
of sent, so flows such as password reset can be tested without a mail server.

Call ``send_email`` from a FastAPI ``BackgroundTasks`` so the request does not
wait for the SMTP round trip.
"""
import logging
import smtplib
from email.message import EmailMessage

from starlette.concurrency import run_in_threadpool

from app.core.config import settings

logger = logging.getLogger(__name__)


def _send_sync(message: EmailMessage) -> None:
    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as smtp:
        if settings.SMTP_STARTTLS:
            smtp.starttls()
        if settings.SMTP_USER:
            smtp.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        smtp.send_message(message)


async def send_email(to: str, subject: str, body: str) -> None:
    """Send, or log when SMTP is not configured. Never raises."""
    if not settings.SMTP_HOST:
        logger.warning("SMTP not configured; email not sent.\nTo: %s\nSubject: %s\n\n%s",
                       to, subject, body)
        return

    message = EmailMessage()
    message["From"] = settings.SMTP_FROM
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)
    try:
        await run_in_threadpool(_send_sync, message)
    except Exception:
        logger.exception("Failed to send email to %s", to)
