"""Tests for the GeoMonitor API endpoints."""

import pytest
import requests.exceptions
from unittest.mock import patch, Mock
from django.test import Client
from events.models import Event


@pytest.fixture
def api_client():
    return Client()


@pytest.fixture
def seeded_events(db):
    return [
        Event.objects.create(
            usgs_id="test-japan", magnitude=7.5,
            place="18 km SW of Suzu, Japan", time="2024-01-01T07:10:09Z",
            longitude=136.85, latitude=37.29,
            detail_url="https://example.com/test-japan",
            felt=2816, tsunami=True, alert="red",
        ),
        Event.objects.create(
            usgs_id="test-california", magnitude=4.2,
            place="10 km NE of Ridgecrest, California", time="2024-01-29T11:52:07Z",
            longitude=-117.59, latitude=35.67,
            detail_url="https://example.com/test-california",
            felt=85, tsunami=False, alert="green",
        ),
        Event.objects.create(
            usgs_id="test-alaska", magnitude=2.1,
            place="45 km N of Anchorage, Alaska", time="2024-02-15T20:11:45Z",
            longitude=-149.90, latitude=61.62,
            detail_url="https://example.com/test-alaska",
        ),
    ]


class TestEventList:

    def test_returns_all_events(self, api_client, seeded_events):
        response = api_client.get("/api/events/")
        assert response.status_code == 200
        assert len(response.json()["events"]) == 3

    def test_filter_by_min_magnitude(self, api_client, seeded_events):
        response = api_client.get("/api/events/?min_magnitude=4.0")
        data = response.json()
        assert len(data["events"]) == 2
        assert all(e["magnitude"] >= 4.0 for e in data["events"])

    def test_filter_by_keyword(self, api_client, seeded_events):
        response = api_client.get("/api/events/?keyword=Japan")
        assert len(response.json()["events"]) == 1

    def test_filter_by_keyword_case_insensitive(self, api_client, seeded_events):
        response = api_client.get("/api/events/?keyword=california")
        assert len(response.json()["events"]) == 1

    def test_limit_results(self, api_client, seeded_events):
        response = api_client.get("/api/events/?limit=2")
        assert len(response.json()["events"]) == 2

    def test_sort_by_magnitude_desc(self, api_client, seeded_events):
        response = api_client.get("/api/events/?sort=magnitude&order=desc")
        events = response.json()["events"]
        assert events[0]["magnitude"] == 7.5
        assert events[-1]["magnitude"] == 2.1

    def test_sort_by_magnitude_asc(self, api_client, seeded_events):
        response = api_client.get("/api/events/?sort=magnitude&order=asc")
        events = response.json()["events"]
        assert events[0]["magnitude"] == 2.1

    def test_empty_database(self, api_client, db):
        response = api_client.get("/api/events/")
        assert response.status_code == 200
        assert response.json()["events"] == []


class TestEventDetail:

    def test_returns_event_by_usgs_id(self, api_client, seeded_events):
        response = api_client.get("/api/events/test-japan/")
        assert response.status_code == 200
        assert response.json()["event"]["magnitude"] == 7.5

    def test_returns_404_for_missing_event(self, api_client, db):
        response = api_client.get("/api/events/nonexistent/")
        assert response.status_code == 404


MOCK_USGS_RESULTS = [
    {
        "id": "uslive001", "magnitude": 5.5,
        "place": "Live Quake, Pacific", "time": "2024-03-01T10:00:00Z",
        "longitude": -150.0, "latitude": 40.0,
        "detail_url": "https://example.com/uslive001",
        "felt": 100, "tsunami": 0, "alert": "green",
    }
]


class TestEarthquakesLive:

    @patch("events.views.fetch_live_earthquakes")
    def test_returns_live_data(self, mock_fetch, api_client, db):
        mock_fetch.return_value = MOCK_USGS_RESULTS
        response = api_client.get("/api/earthquakes/live/")
        assert response.status_code == 200
        assert len(response.json()["earthquakes"]) == 1

    @patch("events.views.fetch_live_earthquakes")
    def test_passes_query_params(self, mock_fetch, api_client, db):
        mock_fetch.return_value = []
        api_client.get("/api/earthquakes/live/?min_magnitude=4.0&limit=5&period=week")
        mock_fetch.assert_called_once_with(min_magnitude=4.0, limit=5, period="week")

    @patch("events.views.fetch_live_earthquakes")
    def test_returns_503_on_timeout(self, mock_fetch, api_client, db):
        mock_fetch.side_effect = requests.exceptions.Timeout()
        response = api_client.get("/api/earthquakes/live/")
        assert response.status_code == 503

    @patch("events.views.fetch_live_earthquakes")
    def test_returns_503_on_connection_error(self, mock_fetch, api_client, db):
        mock_fetch.side_effect = requests.exceptions.ConnectionError()
        response = api_client.get("/api/earthquakes/live/")
        assert response.status_code == 503
