from datetime import date, datetime, time, timedelta


class TimeUtils:
    @staticmethod
    def get_week_start_datetime() -> datetime:
        today = date.today()
        return datetime.combine(today - timedelta(days=today.weekday()), time.min).astimezone()
