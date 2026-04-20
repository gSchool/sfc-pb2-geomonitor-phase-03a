"""Tests for display formatting functions."""

from display import (
    format_earthquake,
    format_significant_earthquake,
    display_earthquakes,
    display_summary,
)


SAMPLE_QUAKE = {
    "id": "us7000m4wl",
    "magnitude": 7.5,
    "place": "18 km SW of Suzu, Japan",
    "time": "2024-01-01 07:10 UTC",
    "longitude": 136.85,
    "latitude": 37.29,
    "url": "https://earthquake.usgs.gov/earthquakes/eventpage/us7000m4wl",
    "felt": 2816,
    "tsunami": 1,
    "alert": "red",
}

SAMPLE_QUAKE_MINIMAL = {
    "id": "ak024bexz7n5",
    "magnitude": 2.1,
    "place": "45 km N of Anchorage, Alaska",
    "time": "2024-02-15 20:11 UTC",
    "longitude": -149.90,
    "latitude": 61.62,
    "url": "https://earthquake.usgs.gov/earthquakes/eventpage/ak024bexz7n5",
    "felt": None,
    "tsunami": 0,
    "alert": None,
}


class TestFormatEarthquake:

    def test_includes_magnitude(self):
        result = format_earthquake(SAMPLE_QUAKE)
        assert "7.5" in result

    def test_includes_place(self):
        result = format_earthquake(SAMPLE_QUAKE)
        assert "Suzu, Japan" in result

    def test_includes_time(self):
        result = format_earthquake(SAMPLE_QUAKE)
        assert "2024-01-01" in result

    def test_returns_string(self):
        result = format_earthquake(SAMPLE_QUAKE)
        assert isinstance(result, str)

    def test_handles_missing_fields(self):
        result = format_earthquake({"magnitude": 3.0})
        assert "3.0" in result


class TestFormatSignificantEarthquake:

    def test_includes_felt_count(self):
        result = format_significant_earthquake(SAMPLE_QUAKE)
        assert "2,816" in result

    def test_includes_tsunami_warning(self):
        result = format_significant_earthquake(SAMPLE_QUAKE)
        assert "TSUNAMI" in result

    def test_includes_alert_level(self):
        result = format_significant_earthquake(SAMPLE_QUAKE)
        assert "RED" in result

    def test_no_extras_when_fields_are_none(self):
        result = format_significant_earthquake(SAMPLE_QUAKE_MINIMAL)
        # Should still have the base format but no extra line
        assert "2.1" in result
        assert "TSUNAMI" not in result


class TestDisplayEarthquakes:

    def test_empty_list_prints_no_results(self, capsys):
        display_earthquakes([])
        captured = capsys.readouterr()
        assert "no earthquakes" in captured.out.lower()

    def test_non_empty_list_prints_count(self, capsys):
        display_earthquakes([SAMPLE_QUAKE, SAMPLE_QUAKE_MINIMAL])
        captured = capsys.readouterr()
        assert "2" in captured.out

    def test_prints_each_earthquake(self, capsys):
        display_earthquakes([SAMPLE_QUAKE, SAMPLE_QUAKE_MINIMAL])
        captured = capsys.readouterr()
        assert "Japan" in captured.out
        assert "Alaska" in captured.out


class TestDisplaySummary:

    def test_prints_total_count(self, capsys):
        display_summary([SAMPLE_QUAKE, SAMPLE_QUAKE_MINIMAL])
        captured = capsys.readouterr()
        assert "2" in captured.out

    def test_prints_strongest(self, capsys):
        display_summary([SAMPLE_QUAKE, SAMPLE_QUAKE_MINIMAL])
        captured = capsys.readouterr()
        assert "7.5" in captured.out

    def test_prints_average(self, capsys):
        display_summary([SAMPLE_QUAKE, SAMPLE_QUAKE_MINIMAL])
        captured = capsys.readouterr()
        assert "4.8" in captured.out

    def test_empty_list_prints_nothing(self, capsys):
        display_summary([])
        captured = capsys.readouterr()
        assert captured.out == ""
