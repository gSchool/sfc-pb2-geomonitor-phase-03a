"""View functions for the GeoMonitor API (GET-only + USGS proxy)."""

import requests.exceptions
from django.http import JsonResponse
from .models import Event
from .usgs_service import fetch_live_earthquakes


def event_list(request):
    """GET /api/events/ — list all events with optional filtering and sorting."""
    events = Event.objects.all()

    min_mag = request.GET.get("min_magnitude")
    if min_mag is not None:
        events = events.filter(magnitude__gte=float(min_mag))

    keyword = request.GET.get("keyword")
    if keyword is not None:
        events = events.filter(place__icontains=keyword)

    # Convert to list for sorting and limiting
    results = [e.to_dict() for e in events]

    sort_key = request.GET.get("sort")
    if sort_key in ("magnitude", "time"):
        reverse = request.GET.get("order", "desc") != "asc"
        results.sort(key=lambda e: e.get(sort_key, ""), reverse=reverse)

    limit = request.GET.get("limit")
    if limit is not None:
        results = results[: int(limit)]

    return JsonResponse({"events": results})


def event_detail(request, usgs_id):
    """GET /api/events/<usgs_id>/ — single event by USGS ID."""
    try:
        event = Event.objects.get(usgs_id=usgs_id)
    except Event.DoesNotExist:
        return JsonResponse({"error": "Event not found"}, status=404)
    return JsonResponse({"event": event.to_dict()})


def earthquakes_live(request):
    """GET /api/earthquakes/live/ — proxy to the USGS Earthquake API."""
    min_mag = request.GET.get("min_magnitude")
    if min_mag is not None:
        min_mag = float(min_mag)

    limit = request.GET.get("limit")
    if limit is not None:
        limit = int(limit)

    period = request.GET.get("period", "day")

    try:
        earthquakes = fetch_live_earthquakes(
            min_magnitude=min_mag,
            limit=limit,
            period=period,
        )
    except requests.exceptions.Timeout:
        return JsonResponse({"error": "USGS API timed out. Try again shortly."}, status=503)
    except requests.exceptions.ConnectionError:
        return JsonResponse({"error": "Could not connect to the USGS API."}, status=503)
    except requests.exceptions.HTTPError as e:
        return JsonResponse({"error": f"USGS API error: {e}"}, status=503)

    return JsonResponse({"earthquakes": earthquakes})
