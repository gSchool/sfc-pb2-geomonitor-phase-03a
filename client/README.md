# GeoMonitor Client — Phase I

A command-line tool that fetches and displays live earthquake data from the USGS.

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
# Show today's earthquakes (default)
python main.py

# Filter by minimum magnitude
python main.py --magnitude 4.5

# Filter by location keyword
python main.py --keyword Alaska

# Show only recent earthquakes (last N hours)
python main.py --hours 6

# Change time period (hour, day, week, month)
python main.py --period week

# Sort by time instead of magnitude
python main.py --sort time

# Significant earthquake mode (M >= 4.5 with extra details)
python main.py --significant

# Combine options
python main.py --magnitude 3.0 --keyword California --period week --sort time
```

## Running Tests

```bash
pytest
```

## Architecture

```
client/
├── usgs_client.py    ← Request layer: HTTP communication with USGS
├── earthquake.py      ← Transform layer: parsing, filtering, sorting
├── display.py         ← Display layer: terminal output formatting
├── main.py            ← Entry point and CLI argument parsing
├── tests/             ← Full test coverage
└── requirements.txt
```
