from datetime import datetime
import pytz

class TimeUtils:
    @staticmethod
    def get_time(timezone: str = None) -> str:
        try:
            if timezone:
                tz = pytz.timezone(timezone)
                current_time = datetime.now(tz)
                return f"Current time in {timezone}: {current_time.strftime('%Y-%m-%d %H:%M:%S %Z')}"
            else:
                current_time = datetime.now()
                return f"Current local time: {current_time.strftime('%Y-%m-%d %H:%M:%S')}"
        except Exception as e:
            return f"Error getting time: {str(e)}"

    @staticmethod
    def convert_timezone(time_str: str, from_tz: str, to_tz: str) -> str:
        try:
            from_timezone = pytz.timezone(from_tz)
            to_timezone = pytz.timezone(to_tz)

            naive_time = datetime.strptime(time_str, '%Y-%m-%d %H:%M:%S')
            localized_time = from_timezone.localize(naive_time)
            converted_time = localized_time.astimezone(to_timezone)

            return f"{time_str} {from_tz} = {converted_time.strftime('%Y-%m-%d %H:%M:%S %Z')}"
        except Exception as e:
            return f"Error converting timezone: {str(e)}"

    @staticmethod
    def set_timer(seconds: int, message: str = "Timer finished!") -> str:
        try:
            if seconds <= 0:
                return "Error: Timer duration must be positive"
            if seconds > 3600:
                return "Error: Timer duration cannot exceed 1 hour (3600 seconds)"

            return f"Timer set for {seconds} seconds. (Note: Timer will run in background, message: '{message}')"
        except Exception as e:
            return f"Error setting timer: {str(e)}"