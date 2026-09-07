from datetime import date

from resend.exceptions import ResendError

from app import models
from app.celery_app import celery_app
from app.database import SessionLocal
from app.services.mail.mailer import send_mail
from app.services.mail.templates import streak_report_content, welcome_email_content
from app.services.streaks import calculate_streaks


# Helper functions for tasks
def get_user_or_raise(db, user_id: int) -> models.User:
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise ValueError(f"User {user_id} not found")
    return user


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
        user = get_user_or_raise(db, user_id)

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


@celery_app.task(
    bind=True,
    autoretry_for=(ConnectionError, TimeoutError, ResendError),
    retry_backoff=2,
    retry_backoff_max=12,
    max_retries=3,
)
def send_streak_report(self, user_id: int):
    db = SessionLocal()
    try:
        user = get_user_or_raise(db, user_id)

        activity_datetimes = (
            db.query(models.ActivityLog.date).filter(models.ActivityLog.user_id == user_id).all()
        )

        # takes only date part of datetimes
        activity_dates = [row.date.date() for row in activity_datetimes]

        today = date.today()

        current_streak, longest_streak = calculate_streaks(activity_dates, today)

        subject, html = streak_report_content(current_streak, longest_streak, activity_dates, today)

        result = send_mail(user.email, subject, html)
        return result

    finally:
        db.close()
