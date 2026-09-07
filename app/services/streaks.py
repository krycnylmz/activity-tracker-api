from datetime import date, timedelta


def calculate_streaks(activity_dates: list[date], today: date | None = None) -> tuple[int, int]:
    if today is None:
        today = date.today()

    sorted_unique_dates = sorted(set(activity_dates))

    if not sorted_unique_dates:
        return (0, 0)

    longest_streak = 1
    running_streak = 1

    for i in range(1, len(sorted_unique_dates)):
        prev_date = sorted_unique_dates[i - 1]
        current_date = sorted_unique_dates[i]

        # if there is no gap between current date and previous date
        if current_date == prev_date + timedelta(days=1):
            # continue with next date
            running_streak += 1

        # if there is a gap between them
        else:
            running_streak = 1

        if running_streak > longest_streak:
            longest_streak = running_streak

    current_streak = 0
    date_set = set(sorted_unique_dates)

    while today in date_set:
        current_streak += 1

        today = today - timedelta(days=1)

    return current_streak, longest_streak
