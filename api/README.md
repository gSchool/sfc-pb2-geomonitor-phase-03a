# GeoMonitor API — Phase II (Perfected)

Django API backed by a database with GET endpoints and a live USGS proxy.

## Setup

```bash
cd api
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_events
python manage.py runserver
```

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | /api/events/ | List events (?min_magnitude, ?keyword, ?limit, ?sort, ?order) |
| GET | /api/events/\<usgs_id\>/ | Single event by USGS ID (404 if missing) |
| GET | /api/earthquakes/live/ | USGS proxy (?min_magnitude, ?limit, ?period) |

## Management Commands

```bash
python manage.py seed_events       # Seed DB from geomonitor.json
python manage.py import_usgs       # Import live USGS data (skips duplicates)
```

## Running Tests

```bash
pytest
```
