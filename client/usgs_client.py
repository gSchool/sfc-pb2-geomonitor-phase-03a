"""Handles HTTP communication with the USGS Earthquake API."""

import requests
from datetime import datetime, timedelta, timezone

USGS_BASE_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"


def _calculate_start_time(period):
    """Calculate an ISO-format start time string based on the given time period.

    Args:
        period: One of "hour", "day", "week", "month".

    Returns:
        A string like "2024-03-15T08:00:00" suitable for the USGS starttime param.
    """
    now = datetime.now(timezone.utc)
    periods = {
        "hour": timedelta(hours=1),
        "day": timedelta(days=1),
        "week": timedelta(weeks=1),
        "month": timedelta(days=30),
    }
    delta = periods.get(period, timedelta(days=1))
    start = now - delta
    return start.strftime("%Y-%m-%dT%H:%M:%S")


def fetch_earthquakes(time_period="day", min_magnitude=None, limit=None):
    """Fetch earthquake data from the USGS Earthquake API.

    Args:
        time_period: One of "hour", "day", "week", "month" (default "day").
        min_magnitude: Minimum magnitude filter (float, optional).
        limit: Maximum number of results to return (int, optional).

    Returns:
        A list of raw GeoJSON feature dicts from the USGS API.

    Raises:
        requests.exceptions.Timeout: If the request takes longer than 10 seconds.
        requests.exceptions.ConnectionError: If the USGS API cannot be reached.
        requests.exceptions.HTTPError: If the USGS API returns a non-success status.
    """
    params = {
        "format": "geojson",
        "starttime": _calculate_start_time(time_period),
    }
    if min_magnitude is not None:
        params["minmagnitude"] = min_magnitude
    if limit is not None:
        params["limit"] = limit

    response = requests.get(USGS_BASE_URL, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()
    return data.get("features", [])
