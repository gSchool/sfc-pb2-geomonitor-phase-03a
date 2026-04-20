"""Seed the database from data/geomonitor.json."""

import json
from pathlib import Path
from django.core.management.base import BaseCommand
from events.models import Event


class Command(BaseCommand):
    help = "Seed the database with earthquake events from geomonitor.json"

    def handle(self, *args, **options):
        data_file = Path(__file__).resolve().parent.parent.parent.parent / "data" / "geomonitor.json"

        if not data_file.exists():
            self.stderr.write(f"Data file not found: {data_file}")
            return

        with open(data_file, "r") as f:
            data = json.load(f)

        created = 0
        skipped = 0
        for raw in data.get("events", []):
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
                detail_url=raw["detail_url"],
                felt=raw.get("felt") or 0,
                tsunami=bool(raw.get("tsunami", 0)),
                alert=raw.get("alert") or "",
            )
            created += 1

        self.stdout.write(
            self.style.SUCCESS(f"Seed complete: {created} created, {skipped} skipped.")
        )
