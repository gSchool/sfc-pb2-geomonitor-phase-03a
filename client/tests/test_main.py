"""Tests for error handling in the main application flow.

These tests are FAILING — your job is to add error handling to the run()
function in main.py so that network failures are caught and handled
gracefully instead of crashing the app.
"""

import requests.exceptions
from unittest.mock import patch
from main import run


class TestErrorHandling:
    """The app should handle network failures gracefully — no tracebacks."""

    @patch("main.fetch_earthquakes")
    def test_handles_timeout_without_crashing(self, mock_fetch, capsys):
        """When the USGS API times out, the app should not crash."""
        mock_fetch.side_effect = requests.exceptions.Timeout()

        run()  # Should not raise an exception

        captured = capsys.readouterr()
        assert len(captured.out) > 0, "Expected an error message printed to the user"

    @patch("main.fetch_earthquakes")
    def test_handles_connection_error_without_crashing(self, mock_fetch, capsys):
        """When the USGS can't be reached, the app should not crash."""
        mock_fetch.side_effect = requests.exceptions.ConnectionError()

        run()

        captured = capsys.readouterr()
        assert len(captured.out) > 0, "Expected an error message printed to the user"

    @patch("main.fetch_earthquakes")
    def test_handles_http_error_without_crashing(self, mock_fetch, capsys):
        """When the USGS returns a bad status code, the app should not crash."""
        mock_fetch.side_effect = requests.exceptions.HTTPError("500 Server Error")

        run()

        captured = capsys.readouterr()
        assert len(captured.out) > 0, "Expected an error message printed to the user"
