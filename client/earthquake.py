"""Pure functions for parsing, filtering, and sorting earthquake data."""

from datetime import datetime, timedelta, timezone


def parse_earthquake(feature):
    """Convert a raw USGS GeoJSON feature into a simplified earthquake dict.

    Args:
        feature: A single GeoJSON feature dict from the USGS API response.

    Returns:
        A dict with keys: id, magnitude, place, time, longitude, latitude,
        url, felt, tsunami, alert.
    """
    properties = feature.get("properties", {})
    geometry = feature.get("geometry", {})
    coordinates = geometry.get("coordinates", [0, 0, 0])

    time_ms = properties.get("time", 0)
    time_dt = datetime.fromtimestamp(time_ms / 1000, tz=timezone.utc)
    time_str = time_dt.strftime("%Y-%m-%d %H:%M UTC")

    return {
        "id": feature.get("id", ""),
        "magnitude": properties.get("mag", 0.0),
        "place": properties.get("place", "Unknown"),
        "time": time_str,
        "longitude": coordinates[0],
        "latitude": coordinates[1],
        "url": properties.get("url", ""),
        "felt": properties.get("felt"),
        "tsunami": properties.get("tsunami", 0),
        "alert": properties.get("alert"),
    }


def filter_by_magnitude(quakes, min_mag):
    """Filter earthquakes by minimum magnitude.

    Args:
        quakes: List of parsed earthquake dicts.
        min_mag: Minimum magnitude threshold (inclusive).

    Returns:
        A new list containing only earthquakes with magnitude >= min_mag.
    """
    return [q for q in quakes if q.get("magnitude", 0) >= min_mag]


def filter_by_keyword(quakes, keyword):
    """Filter earthquakes by a keyword in the place name (case-insensitive).

    Args:
        quakes: List of parsed earthquake dicts.
        keyword: Search string to match against the place field.

    Returns:
        A new list containing only earthquakes whose place contains the keyword.
    """
    keyword_lower = keyword.lower()
    return [q for q in quakes if keyword_lower in q.get("place", "").lower()]


def sort_earthquakes(quakes, key="magnitude", reverse=True):
    """Sort earthquakes by a given key.

    Args:
        quakes: List of parsed earthquake dicts.
        key: The dict key to sort by (default "magnitude"). Also accepts "time".
        reverse: If True, sort descending (default True).

    Returns:
        A new sorted list.
    """
    return sorted(quakes, key=lambda q: q.get(key, ""), reverse=reverse)


def filter_by_time(quakes, hours):
    """Filter earthquakes to only those within the last N hours.

    Args:
        quakes: List of parsed earthquake dicts.
        hours: Number of hours to look back from now.

    Returns:
        A new list containing only recent earthquakes.
    """
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)

    def is_recent(quake):
        try:
            quake_time = datetime.strptime(quake["time"], "%Y-%m-%d %H:%M UTC")
            quake_time = quake_time.replace(tzinfo=timezone.utc)
            return quake_time >= cutoff
        except (ValueError, KeyError):
            return False

    return [q for q in quakes if is_recent(q)]
