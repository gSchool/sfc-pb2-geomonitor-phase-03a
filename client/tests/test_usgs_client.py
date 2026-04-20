"""Tests for the USGS client module.

These tests are PASSING — read them as examples of how to structure your own tests.
Notice how they use unittest.mock.patch to replace the real requests.get call
with a mock, so the tests never actually hit the internet.
"""

from unittest.mock import patch, Mock
from usgs_client import fetch_earthquakes


class TestFetchEarthquakes:
    """Tests for the fetch_earthquakes function."""

    @patch("usgs_client.requests.get")
    def test_returns_features_on_success(self, mock_get):
        """fetch_earthquakes returns a list of features from the API response."""
        mock_response = Mock()
        mock_response.json.return_value = {
            "type": "FeatureCollection",
            "features": [
                {"id": "us001", "properties": {"mag": 5.0}},
                {"id": "us002", "properties": {"mag": 3.2}},
            ],
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = fetch_earthquakes()

        assert len(result) == 2
        assert result[0]["id"] == "us001"

    @patch("usgs_client.requests.get")
    def test_passes_geojson_format(self, mock_get):
        """fetch_earthquakes always requests GeoJSON format."""
        mock_response = Mock()
        mock_response.json.return_value = {"features": []}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        fetch_earthquakes()

        call_kwargs = mock_get.call_args
        assert call_kwargs[1]["params"]["format"] == "geojson"

    @patch("usgs_client.requests.get")
    def test_passes_min_magnitude_when_provided(self, mock_get):
        """fetch_earthquakes includes minmagnitude param when specified."""
        mock_response = Mock()
        mock_response.json.return_value = {"features": []}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        fetch_earthquakes(min_magnitude=4.5)

        call_kwargs = mock_get.call_args
        assert call_kwargs[1]["params"]["minmagnitude"] == 4.5

    @patch("usgs_client.requests.get")
    def test_does_not_pass_min_magnitude_when_not_provided(self, mock_get):
        """fetch_earthquakes omits minmagnitude when not specified."""
        mock_response = Mock()
        mock_response.json.return_value = {"features": []}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        fetch_earthquakes()

        call_kwargs = mock_get.call_args
        assert "minmagnitude" not in call_kwargs[1]["params"]

    @patch("usgs_client.requests.get")
    def test_passes_limit_when_provided(self, mock_get):
        """fetch_earthquakes includes limit param when specified."""
        mock_response = Mock()
        mock_response.json.return_value = {"features": []}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        fetch_earthquakes(limit=10)

        call_kwargs = mock_get.call_args
        assert call_kwargs[1]["params"]["limit"] == 10

    @patch("usgs_client.requests.get")
    def test_uses_timeout(self, mock_get):
        """fetch_earthquakes sets a timeout on the HTTP request."""
        mock_response = Mock()
        mock_response.json.return_value = {"features": []}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        fetch_earthquakes()

        call_kwargs = mock_get.call_args
        assert call_kwargs[1]["timeout"] == 10

    @patch("usgs_client.requests.get")
    def test_returns_empty_list_when_no_features(self, mock_get):
        """fetch_earthquakes returns an empty list when the API has no results."""
        mock_response = Mock()
        mock_response.json.return_value = {"features": []}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = fetch_earthquakes()

        assert result == []

    @patch("usgs_client.requests.get")
    def test_calls_raise_for_status(self, mock_get):
        """fetch_earthquakes calls raise_for_status to surface HTTP errors."""
        mock_response = Mock()
        mock_response.json.return_value = {"features": []}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        fetch_earthquakes()

        mock_response.raise_for_status.assert_called_once()
