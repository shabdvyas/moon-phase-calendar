#!/usr/bin/env python3
"""Moon Phase Calendar - show the moon phase for any date, or a whole month.

Uses the known new moon of 2000-01-06 18:14 UTC and the average synodic
month (29.530588853 days) - accurate to about a day.

Examples:
    python3 moon_phase_calendar.py
    python3 moon_phase_calendar.py --date 2026-12-07
    python3 moon_phase_calendar.py --month 2026 12
"""

import argparse
import sys
from datetime import date, datetime, timedelta

SYNODIC_MONTH = 29.530588853
REFERENCE_NEW_MOON = datetime(2000, 1, 6, 18, 14)  # a known new moon

PHASES = [
    (0.0, "New Moon", "🌑"),
    (1.0, "Waxing Crescent", "🌒"),
    (7.0, "First Quarter", "🌓"),
    (13.0, "Waxing Gibbous", "🌔"),
    (15.0, "Full Moon", "🌕"),
    (21.0, "Waning Gibbous", "🌖"),
    (22.5, "Last Quarter", "🌗"),
    (27.0, "Waning Crescent", "🌘"),
]


def moon_age(day):
    """Age of the moon in days (0 = new moon) for a date/datetime."""
    if isinstance(day, date) and not isinstance(day, datetime):
        day = datetime(day.year, day.month, day.day, 12, 0)
    days = (day - REFERENCE_NEW_MOON).total_seconds() / 86400
    return days % SYNODIC_MONTH


def phase_for(age):
    """Return (phase name, emoji, illumination %) for a moon age."""
    name, emoji = "New Moon", "🌑"
    for start, phase_name, phase_emoji in PHASES:
        if age >= start:
            name, emoji = phase_name, phase_emoji
    # Illumination: 0% at new moon, 100% at full moon (~14.77 days).
    import math
    illumination = (1 - math.cos(2 * math.pi * age / SYNODIC_MONTH)) / 2 * 100
    return name, emoji, illumination


def parse_date(text):
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(text.strip(), fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Could not parse date '{text}'. Use YYYY-MM-DD.")


def show_day(day):
    age = moon_age(day)
    name, emoji, illumination = phase_for(age)
    print(f"\n{day} ({day.strftime('%A')})")
    print(f"Moon age:     {age:.1f} days")
    print(f"Phase:        {emoji} {name}")
    print(f"Illumination: {illumination:.0f}%\n")


def show_month(year, month):
    print(f"\nMoon phases - {date(year, month, 1).strftime('%B %Y')}")
    print("-" * 44)
    day = date(year, month, 1)
    while day.month == month:
        age = moon_age(day)
        name, emoji, _ = phase_for(age)
        # Only print days near a phase change, plus every day's age briefly.
        print(f"{day} ({day.strftime('%a')})  age {age:5.1f}d  {emoji} {name}")
        day += timedelta(days=1)
    print()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Show the moon phase for a date or month.")
    parser.add_argument("--date", help="Date to check, YYYY-MM-DD (default: today)")
    parser.add_argument("--month", type=int, nargs=2, metavar=("YEAR", "MONTH"),
                        help="Show every day of a month, e.g. --month 2026 12")
    args = parser.parse_args(argv)

    try:
        if args.month:
            year, month = args.month
            if not 1 <= month <= 12:
                print("Error: month must be 1-12.")
                return 1
            show_month(year, month)
        else:
            day = parse_date(args.date) if args.date else date.today()
            show_day(day)
    except ValueError as exc:
        print(f"Error: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
