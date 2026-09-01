import os

import resend
from dotenv import load_dotenv

load_dotenv()

resend.api_key = os.getenv("RESEND_API_KEY")


def send_mail(to_email: str, subject: str, html: str):
    mail = {
        "from": "onboarding@resend.dev",
        "to": [to_email],
        "subject": subject,
        "html": html,
    }
    return resend.Emails.send(mail)
