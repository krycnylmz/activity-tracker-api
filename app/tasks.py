from app.celery_app import celery_app
from app.services.mail.mailer import send_mail
from app.services.mail.templates import welcome_email_content


@celery_app.task
def send_welcome_email(to_email: str, name: str):
    subject, html = welcome_email_content(name)
    result = send_mail(to_email, subject, html)
    return result
