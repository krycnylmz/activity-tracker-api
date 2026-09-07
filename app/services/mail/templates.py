from datetime import date, timedelta


def welcome_email_content(name: str) -> tuple[str, str]:
    subject = "Welcome to Activity Tracker!"
    html = f"<h1>Welcome, {name}!</h1><p>Thanks for joining.</p>"
    return subject, html


def streak_report_content(
    current_streak: int, longest_streak: int, activity_dates: list[date], today: date
) -> tuple[str, str]:
    subject = "Your Activity Streak Report"

    activity_set = set(activity_dates)

    # build the last 14 days, oldest first
    days = [today - timedelta(days=i) for i in range(13, -1, -1)]

    boxes = ""
    for day in days:
        color = "#4CAF50" if day in activity_set else "#e0e0e0"
        boxes += (
            f'<div style="width: 20px; height: 20px; '
            f'background: {color}; border-radius: 4px;"></div>'
        )

    html = f"""
    <h2>Your Activity Streak Report</h2>
    <div style="display: flex; gap: 4px; margin: 16px 0;">
        {boxes}
    </div>
    <p><strong>Current streak:</strong> {current_streak} day(s)</p>
    <p><strong>Longest streak:</strong> {longest_streak} day(s)</p>
    """

    return subject, html
