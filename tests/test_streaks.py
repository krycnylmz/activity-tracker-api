from datetime import date

from app.services.streaks import calculate_streaks


def test_empty_activity_list():
    current, longest = calculate_streaks([], today=date(2026, 9, 6))
    assert current == 0
    assert longest == 0


def test_single_day_is_today():
    dates = [date(2026, 9, 6)]
    current, longest = calculate_streaks(dates, today=date(2026, 9, 6))
    assert current == 1
    assert longest == 1


def test_single_day_not_today_breaks_current_streak():
    dates = [date(2026, 9, 1)]
    current, longest = calculate_streaks(dates, today=date(2026, 9, 6))
    assert current == 0
    assert longest == 1


def test_consecutive_days_ending_today():
    dates = [date(2026, 9, 4), date(2026, 9, 5), date(2026, 9, 6)]
    current, longest = calculate_streaks(dates, today=date(2026, 9, 6))
    assert current == 3
    assert longest == 3


def test_gap_breaks_current_but_not_longest():
    # 1-2-3 (long streak), gap (4), 5-6 (short, up to date streak)
    dates = [
        date(2026, 9, 1),
        date(2026, 9, 2),
        date(2026, 9, 3),
        date(2026, 9, 5),
        date(2026, 9, 6),
    ]
    current, longest = calculate_streaks(dates, today=date(2026, 9, 6))
    assert current == 2
    assert longest == 3


def test_gap_right_before_today_resets_current_to_zero():
    # last activity was 3 days ago, "today" and "yesterday" have no activity
    dates = [date(2026, 9, 1), date(2026, 9, 2), date(2026, 9, 3)]
    current, longest = calculate_streaks(dates, today=date(2026, 9, 6))
    assert current == 0
    assert longest == 3


def test_duplicate_dates_counted_once():
    dates = [date(2026, 9, 6), date(2026, 9, 6), date(2026, 9, 5)]
    current, longest = calculate_streaks(dates, today=date(2026, 9, 6))
    assert current == 2
    assert longest == 2


def test_unsorted_input_still_works():
    dates = [date(2026, 9, 6), date(2026, 9, 4), date(2026, 9, 5)]
    current, longest = calculate_streaks(dates, today=date(2026, 9, 6))
    assert current == 3
    assert longest == 3
