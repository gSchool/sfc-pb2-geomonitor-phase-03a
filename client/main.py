"""GeoMonitor CLI — Phase II entry point."""

import sys

import requests.exceptions
from api_client import get_events, get_event, get_live_earthquakes
from earthquake import sort_earthquakes
from display import display_earthquakes, display_summary


def show_events(min_magnitude=None, keyword=None):
    """Fetch and display events from the Django API."""
    try:
        events = get_events(min_magnitude=min_magnitude, keyword=keyword)
    except requests.exceptions.ConnectionError:
        print("\nCould not connect to the GeoMonitor API.")
        print("Is the Django server running? (cd api && python manage.py runserver)")
        return
    except requests.exceptions.HTTPError as e:
        print(f"\nAPI error: {e}")
        return

    events = sort_earthquakes(events, key="magnitude", reverse=True)
    display_earthquakes(events)
    display_summary(events)


def show_live(min_magnitude=None, limit=None, period=None):
    """Fetch and display live USGS data via the proxy."""
    try:
        quakes = get_live_earthquakes(
            min_magnitude=min_magnitude, limit=limit, period=period,
        )
    except requests.exceptions.ConnectionError:
        print("\nCould not connect to the GeoMonitor API.")
        return
    except requests.exceptions.HTTPError as e:
        print(f"\nAPI error: {e}")
        return

    quakes = sort_earthquakes(quakes, key="magnitude", reverse=True)
    display_earthquakes(quakes)
    display_summary(quakes)


def run(args=None):
    """Main entry point."""
    if args is None:
        args = sys.argv[1:]

    print("GeoMonitor — Earthquake Tracker")
    print("=" * 40)

    if not args:
        print("\nCommands:")
        print("  events                         Browse earthquake events")
        print("  events --magnitude 4.0         Filter by min magnitude")
        print("  events --keyword Japan         Filter by location keyword")
        print("  live                           Fetch live USGS data")
        print("  live --magnitude 4.5           Live, filtered")
        print("  live --period week --limit 20  Live, past week")
        return

    command = args[0]

    if command == "events":
        mag = None
        keyword = None
        i = 1
        while i < len(args):
            if args[i] == "--magnitude" and i + 1 < len(args):
                mag = float(args[i + 1])
                i += 2
            elif args[i] == "--keyword" and i + 1 < len(args):
                keyword = args[i + 1]
                i += 2
            else:
                i += 1
        show_events(min_magnitude=mag, keyword=keyword)

    elif command == "live":
        mag = None
        limit = None
        period = None
        i = 1
        while i < len(args):
            if args[i] == "--magnitude" and i + 1 < len(args):
                mag = float(args[i + 1])
                i += 2
            elif args[i] == "--limit" and i + 1 < len(args):
                limit = int(args[i + 1])
                i += 2
            elif args[i] == "--period" and i + 1 < len(args):
                period = args[i + 1]
                i += 2
            else:
                i += 1
        show_live(min_magnitude=mag, limit=limit, period=period)

    else:
        print(f"\nUnknown command: {command}")
        print("Run with no arguments to see available commands.")


if __name__ == "__main__":
    run()
