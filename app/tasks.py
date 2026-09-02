from resend.exceptions import ResendError

from app.celery_app import celery_app
from app.services.mail.mailer import send_mail
from app.services.mail.templates import welcome_email_content


@celery_app.task(
    bind=True,
    autoretry_for=(
        ConnectionError,
        TimeoutError,
        ResendError,
    ),  # only retry on transient/network-related errors, not code bugs
    retry_backoff_max=12,  # max waiting time between retries
    max_retries=3,
)
def send_welcome_email(self, to_email: str, name: str):
    subject, html = welcome_email_content(name)
    result = send_mail(to_email, subject, html)
    return result
