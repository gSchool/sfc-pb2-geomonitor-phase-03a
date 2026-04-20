# GeoMonitor — Phase II (Perfected)

A Python application that tracks earthquake activity using live data from the U.S. Geological Survey.

## Project Structure

```
geomonitor/
├── client/     ← CLI application (fetches from the Django API)
└── api/        ← Django API with database + USGS proxy
```

This is a **monorepo**. The client and API communicate over HTTP.

**You'll need two terminal windows:**
- Terminal 1: `cd api && python manage.py runserver`
- Terminal 2: `cd client && python main.py events`

## Quick Start

```bash
# API
cd api
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_events
python manage.py runserver

# Client (separate terminal)
cd client
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python main.py events
python main.py live
```
