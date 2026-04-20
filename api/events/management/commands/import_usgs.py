"""Import live USGS earthquake data into the database (stretch goal S8)."""

from django.core.management.base import BaseCommand
from events.models import Event
from events.usgs_service import fetch_live_earthquakes


class Command(BaseCommand):
    help = "Fetch live USGS data and import new events into the database"

    def add_arguments(self, parser):
        parser.add_argument(
            "--period",
            default="week",
            help="Time period: hour, day, week, month (default: week)",
        )

    def handle(self, *args, **options):
        period = options["period"]
        self.stdout.write(f"Fetching USGS data for the past {period}...")

        try:
            live_events = fetch_live_earthquakes(period=period)
        except Exception as e:
            self.stderr.write(f"Failed to fetch USGS data: {e}")
            return

        created = 0
        skipped = 0
        for raw in live_events:
            if Event.objects.filter(usgs_id=raw["id"]).exists():
                skipped += 1
                continue

            Event.objects.create(
                usgs_id=raw["id"],
                magnitude=raw["magnitude"],
                place=raw["place"],
                time=raw["time"],
                longitude=raw["longitude"],
                latitude=raw["latitude"],
                detail_url=raw.get("detail_url", ""),
                felt=raw.get("felt") or 0,
                tsunami=bool(raw.get("tsunami", 0)),
                alert=raw.get("alert") or "",
            )
            created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Import complete: {created} new events ({skipped} already existed, skipped)."
            )
        )
