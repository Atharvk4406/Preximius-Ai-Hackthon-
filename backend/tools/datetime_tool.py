from datetime import datetime, timezone, timedelta
import zoneinfo

def get_datetime_info(location_or_tz: str = "UTC") -> dict:
    """
    Returns current date, time, and timezone information.
    Supports city names / timezone identifiers (e.g. 'UTC', 'Tokyo', 'London', 'New York', 'Asia/Kolkata').
    """
    loc_clean = location_or_tz.strip() if location_or_tz else "UTC"

    # Known common cities / aliases mapping
    city_map = {
        "utc": "UTC",
        "gmt": "GMT",
        "london": "Europe/London",
        "ratnagiri": "Asia/Kolkata",
        "mumbai": "Asia/Kolkata",
        "delhi": "Asia/Kolkata",
        "india": "Asia/Kolkata",
        "ist": "Asia/Kolkata",
        "tokyo": "Asia/Tokyo",
        "japan": "Asia/Tokyo",
        "new york": "America/New_York",
        "nyc": "America/New_York",
        "est": "America/New_York",
        "los angeles": "America/Los_Angeles",
        "la": "America/Los_Angeles",
        "pst": "America/Los_Angeles",
        "san francisco": "America/Los_Angeles",
        "paris": "Europe/Paris",
        "berlin": "Europe/Berlin",
        "sydney": "Australia/Sydney",
        "singapore": "Asia/Singapore",
        "dubai": "Asia/Dubai"
    }

    tz_target = city_map.get(loc_clean.lower(), loc_clean)

    try:
        tz = zoneinfo.ZoneInfo(tz_target)
        now = datetime.now(tz)
    except Exception:
        # Fallback to UTC if timezone string is unknown
        tz = timezone.utc
        now = datetime.now(tz)
        tz_target = f"UTC (Fallback for '{loc_clean}')"

    return {
        "query": loc_clean,
        "timezone": str(tz_target),
        "current_time": now.strftime("%I:%M:%S %p"),
        "current_date": now.strftime("%A, %B %d, %Y"),
        "iso_timestamp": now.isoformat(),
        "utc_offset": now.strftime("%z"),
        "day_of_week": now.strftime("%A"),
        "summary": f"Current time in {loc_clean} ({tz_target}): {now.strftime('%I:%M:%S %p')} on {now.strftime('%A, %B %d, %Y')} (UTC{now.strftime('%z')})."
    }
