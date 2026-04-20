"""Tests for the USGS service module."""

import pytest
import requests.exceptions
from unittest.mock import patch, Mock
from events.usgs_service import fetch_live_earthquakes


MOCK_GEOJSON = {
    "type": "FeatureCollection",
    "features": [
        {
            "type": "Feature",
            "id": "us7000test",
            "properties": {
                "mag": 5.5, "place": "Test Location",
                "time": 1704088209000, "url": "https://example.com",
                "felt": 100, "tsunami": 0, "alert": "green",
            },
            "geometry": {"type": "Point", "coordinates": [-150.0, 40.0, 10.0]},
        }
    ],
}


class TestFetchLiveEarthquakes:

    @patch("events.usgs_service.requests.get")
    def test_returns_transformed_data(self, mock_get):
        mock_response = Mock()
        mock_response.json.return_value = MOCK_GEOJSON
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = fetch_live_earthquakes()
        assert len(result) == 1
        assert result[0]["id"] == "us7000test"
        assert result[0]["magnitude"] == 5.5

    @patch("events.usgs_service.requests.get")
    def test_retries_on_timeout(self, mock_get):
        mock_get.side_effect = requests.exceptions.Timeout()
        with pytest.raises(requests.exceptions.Timeout):
            fetch_live_earthquakes()
        assert mock_get.call_count == 3

    @patch("events.usgs_service.requests.get")
    def test_succeeds_after_retry(self, mock_get):
        mock_response = Mock()
        mock_response.json.return_value = MOCK_GEOJSON
        mock_response.raise_for_status.return_value = None
        mock_get.side_effect = [requests.exceptions.Timeout(), mock_response]

        result = fetch_live_earthquakes()
        assert len(result) == 1
        assert mock_get.call_count == 2
