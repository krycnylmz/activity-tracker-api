def welcome_email_content(name: str) -> tuple[str, str]:
    subject = "Welcome to Activity Tracker!"
    html = f"<h1>Welcome, {name}!</h1><p>Thanks for joining.</p>"
    return subject, html
