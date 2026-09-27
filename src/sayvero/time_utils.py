from datetime import date, datetime, time, timedelta


class TimeUtils:
    @staticmethod
    def get_week_start_datetime() -> datetime:
        today = date.today()
        return datetime.combine(today - timedelta(days=today.weekday()), time.min).astimezone()

    @staticmethod
    def format_spoken_at(value: datetime) -> str:
        local = value.astimezone()
        clock = local.strftime("%I:%M %p").lstrip("0")
        today = date.today()
        if local.date() == today:
            return f"Today, {clock}"
        if local.date() == today - timedelta(days=1):
            return f"Yesterday, {clock}"
        return f"{local:%a, %b} {local.day}, {clock}"
