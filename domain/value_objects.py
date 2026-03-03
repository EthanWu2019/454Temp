"""Value Objects - Structured Timing Data"""

from datetime import datetime, timedelta


class Timestamp:
    """Format: MM/DD/YYYY; HR:MN:AM/PM or time-only formats"""

    _FORMATS = [
        "%m/%d/%Y; %I:%M:%p",
        "%m/%d/%Y; %I:%M:%S:%p",
        "%m/%d/%Y %I:%M:%S %p",
        "%m/%d/%Y %I:%M %p",
        "%I:%M:%S %p",
        "%I:%M %p",
        "%H:%M:%S",
        "%H:%M",
    ]

    def __init__(self, date, time):
        self.date = date  # MM/DD/YYYY
        self.time = time  # HR:MN:AM/PM
        self._datetime = self._parse()

    def _parse(self):
        if self.date:
            raw = f"{self.date}; {self.time}"
        else:
            raw = self.time

        s = raw.strip()
        for fmt in self._FORMATS:
            try:
                dt = datetime.strptime(s, fmt)
                if "Y" not in fmt:
                    now = datetime.now()
                    return dt.replace(year=now.year, month=now.month, day=now.day)
                return dt
            except ValueError:
                continue

        try:
            return datetime.fromisoformat(s)
        except Exception as e:
            raise ValueError(f"Unrecognized timestamp format: {raw}") from e

    def to_datetime(self):
        return self._datetime

    def __sub__(self, other):
        if isinstance(other, Timestamp):
            return self._datetime - other._datetime
        return NotImplemented

    def __lt__(self, other):
        if isinstance(other, Timestamp):
            return self._datetime < other._datetime
        return NotImplemented

    def __le__(self, other):
        if isinstance(other, Timestamp):
            return self._datetime <= other._datetime
        return NotImplemented

    def __gt__(self, other):
        if isinstance(other, Timestamp):
            return self._datetime > other._datetime
        return NotImplemented

    def __ge__(self, other):
        if isinstance(other, Timestamp):
            return self._datetime >= other._datetime
        return NotImplemented

    def __repr__(self):
        return f"Timestamp({self.date}, {self.time})"
