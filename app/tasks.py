from resend.exceptions import ResendError

from app import models
from app.celery_app import celery_app
from app.database import SessionLocal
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
def send_welcome_email(self, user_id: int):
    db = SessionLocal()
    try:
        user = db.query(models.User).filter(models.User.id == user_id).first()

        if not user:
            raise ValueError(f"User {user_id} not found")

        # send the welcome email, if it hasn't been sent yet
        if not user.welcome_email_sent:
            user_email = user.email
            name = user.name

            if not user.name:
                name = user_email.split("@")[0]

            subject, html = welcome_email_content(name)
            result = send_mail(user_email, subject, html)

            if result:
                user.welcome_email_sent = True
                db.commit()

    finally:
        db.close()
