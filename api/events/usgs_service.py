"""Service module for communicating with the USGS Earthquake API."""

import time as time_module
import requests
from datetime import datetime, timedelta, timezone

USGS_BASE_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"

PERIOD_MAP = {
    "hour": timedelta(hours=1),
    "day": timedelta(days=1),
    "week": timedelta(weeks=1),
    "month": timedelta(days=30),
}


def fetch_live_earthquakes(min_magnitude=None, limit=None, period="day"):
    """Fetch live earthquake data from the USGS API with retry logic.

    Retries up to 2 additional times on timeout or connection error,
    with a 1-second pause between attempts.
    """
    params = {"format": "geojson"}

    delta = PERIOD_MAP.get(period, timedelta(days=1))
    start = datetime.now(timezone.utc) - delta
    params["starttime"] = start.strftime("%Y-%m-%dT%H:%M:%S")

    if min_magnitude is not None:
        params["minmagnitude"] = min_magnitude
    if limit is not None:
        params["limit"] = limit

    last_exception = None
    for attempt in range(3):
        try:
            response = requests.get(USGS_BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            return _transform_features(data.get("features", []))
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
            last_exception = e
            if attempt < 2:
                time_module.sleep(1)

    raise last_exception


def _transform_features(features):
    """Transform raw USGS GeoJSON features into simplified dicts."""
    results = []
    for feature in features:
        properties = feature.get("properties", {})
        geometry = feature.get("geometry", {})
        coordinates = geometry.get("coordinates", [0, 0, 0])

        time_ms = properties.get("time", 0)
        time_dt = datetime.fromtimestamp(time_ms / 1000, tz=timezone.utc)

        results.append({
            "id": feature.get("id", ""),
            "magnitude": properties.get("mag", 0.0),
            "place": properties.get("place", "Unknown"),
            "time": time_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "longitude": coordinates[0],
            "latitude": coordinates[1],
            "detail_url": properties.get("url", ""),
            "felt": properties.get("felt") or 0,
            "tsunami": properties.get("tsunami", 0),
            "alert": properties.get("alert") or "",
        })
    return results
